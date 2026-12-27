# Copyright (C) 2026 Arist Kozhevnikov
#
# This file is part of the ooresults Python package, a software to
# compute results of orienteering events.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


import json
from typing import Any
from unittest.mock import Mock
from unittest.mock import patch

import pytest
import requests
from requests import Response
from requests.structures import CaseInsensitiveDict

from ooresults_ocm_plugins.upload.result_upload import ResultAnswer
from ooresults_ocm_plugins.upload.result_upload import ResultUpload


URL = "http://127.0.0.1:8080/cup_import.php"
POST = "ooresults_ocm_plugins.upload.result_upload.requests.post"


def target(url: str) -> ResultUpload:
    return ResultUpload(url=url, token="secret", name="Test Cup")


@pytest.fixture
def response() -> Response:
    response = requests.Response()
    response.status_code = 200
    response._content = b""
    response.headers = CaseInsensitiveDict(
        {"Location": "https://www.example.org/cup_import.php"}
    )
    return response


def assert_called(mock_post: Mock) -> None:
    mock_post.assert_called_once_with(
        url=URL,
        data=b"<ResultList/>",
        headers={
            "Content-Type": "application/xml; charset=utf-8",
            "Accept": "application/json",
            "X-Upload-Token": "secret",
        },
        timeout=(10, 60),
        allow_redirects=False,
    )


def test_upload_sends_result_list_with_token(response: Response) -> None:
    response._content = json.dumps(
        {
            "ok": True,
            "message": "52 results received",
            "review_url": "https://www.example.org/cup.php?page=import&id=7",
        }
    ).encode()

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")

    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(
        ok=True,
        message="52 results received",
        review_url="https://www.example.org/cup.php?page=import&id=7",
    )


def test_upload_error_reported_by_server(response: Response) -> None:
    response.status_code = 401
    response._content = json.dumps({"ok": False, "message": "Invalid token"}).encode()

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")
    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(ok=False, message="Invalid token")


def test_upload_is_only_ok_with_http_status_200(response: Response) -> None:
    response.status_code = 500
    response._content = json.dumps({"ok": True, "message": "something"}).encode()

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")
    assert_called(mock_post=mock_post)
    assert answer.ok is False


def test_upload_answer_is_not_json(response: Response) -> None:
    response.status_code = 500
    response._content = b"<html>\n<body>Internal Server Error</body>\n</html>"

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")
    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(
        ok=False,
        message="Unexpected answer from 127.0.0.1 (HTTP 500): <html> <body>Internal Server Error</body> </html>",
    )


def test_upload_does_not_follow_redirects(response: Response) -> None:
    response.status_code = 301
    response._content = json.dumps(
        {
            "ok": True,
            "message": "52 results received",
            "review_url": "https://www.example.org/cup.php?page=import&id=7",
        }
    ).encode()

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")
    assert_called(mock_post=mock_post)
    assert answer.ok is False
    assert "redirects to https://www.example.org/cup_import.php" in answer.message


@pytest.mark.parametrize("review_url", ["javascript:alert(1)", 42, ""])
def test_upload_invalid_review_url_is_ignored(
    response: Response, review_url: Any
) -> None:
    response.status_code = 200
    response._content = json.dumps(
        {"ok": True, "message": "received", "review_url": review_url}
    ).encode()

    with patch(target=POST, autospec=True, return_value=response) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")
    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(ok=True, message="received", review_url=None)


def test_upload_connection_timeout() -> None:
    with patch(
        target=POST, autospec=True, side_effect=requests.ConnectTimeout()
    ) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")

    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(
        ok=False, message="No answer from 127.0.0.1 (timeout)."
    )


def test_upload_read_timeout() -> None:
    with patch(
        target=POST, autospec=True, side_effect=requests.ReadTimeout()
    ) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")

    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(
        ok=False, message="No answer from 127.0.0.1 (timeout)."
    )


def test_upload_connection_refused() -> None:
    with patch(
        target=POST, autospec=True, side_effect=requests.ConnectionError()
    ) as mock_post:
        answer = target(url=URL).upload(content=b"<ResultList/>")

    assert_called(mock_post=mock_post)
    assert answer == ResultAnswer(
        ok=False,
        message="Cannot connect to 127.0.0.1. Please check the internet connection.",
    )
