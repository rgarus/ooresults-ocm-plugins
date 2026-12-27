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


from ooresults_ocm_plugins.upload.result_upload import ResultAnswer
from tests.conftest import Html


def test_render_answer_if_ok_is_true_and_rewiew_url_is_undefined() -> None:
    answer = ResultAnswer(ok=True, message="test", review_url=None)

    html = Html(text=answer.to_html())
    p_list = html.findall(path=".//div/p")
    assert len(p_list) == 1
    assert p_list[0].text == "Upload successful: test"


def test_render_answer_if_ok_is_false_and_rewiew_url_is_undefined() -> None:
    answer = ResultAnswer(ok=False, message="test", review_url=None)

    html = Html(text=answer.to_html())
    p_list = html.findall(path=".//div/p")
    assert len(p_list) == 1
    assert p_list[0].text == "Upload failed: test"


def test_render_answer_if_rewiew_url_is_defined() -> None:
    answer = ResultAnswer(ok=True, message="test", review_url="abc")

    html = Html(text=answer.to_html())
    p_list = html.findall(path=".//div/p")
    assert len(p_list) == 2
    assert p_list[0].text == "Upload successful: test"

    a = p_list[1].find(path=".//a")
    assert a is not None and a.attrib["href"] == "abc"
