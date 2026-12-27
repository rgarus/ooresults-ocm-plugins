ooresults-ocm-plugins
---------------------

ooresults-ocm-plugins enthält OC München spezifische Plugins für die Python Software ooresults.

1. Upload-Plugin

   Das Upload-Plugin sendet die Ergebnisse eines Wettkampfes als IOF Interface Standard 3.0 ResultList
   per HTTP POST an einen Remote-Server.

ooresults-ocm-plugins benötigt Python 3.11+ und ist unter der GNU AFFERO GENERAL PUBLIC LICENSE, Version 3, lizenziert.


Konfiguration
-------------

Upload-Plugin
^^^^^^^^^^^^^

Der optionale Abschnitt [Upload] mit den Schlüsseln "url", "token" und "name" in der Konfigurationsdatei
der ooresults-Software ermöglicht es, die Ergebnisse einer Veranstaltung als IOF 3.0 ResultList
an einen anderen Server (z.B. der Webseite einer Laufserie) zu senden:

.. code-block::

   [ocm.upload]
   url = https://cup.oc-muenchen.de/cup_import.php
   token = <geheimer Schlüssel>
   name = Munich O-Cup

Ist <url> gesetzt, erscheint im Tab Entries der Button "Upload ..." und im Upload-Dialog ein Eintrag "Upload to <name>".
Bei Auswahl dieses Eintrags werden die Ergebnisse des ausgewählten Wettkampfes als
IOF Interface Standard 3.0 ResultList (wie Export "IOF Interface Standard 3.0 Result List")
per HTTP POST an <url> gesendet. Der <token> wird im Header "X-Upload-Token" mitgesendet.
Fehlt <name>, wird der Rechnername aus <url> angezeigt.

Der empfangende Server antwortet mit einem JSON-Objekt, z.B.
``{"ok": true, "message": "52 Ergebnisse empfangen", "review_url": "https://..."}``.
message wird angezeigt, review_url (optional) als Link zur Prüfung der Daten.

.. note::

   <url> muss mit https:// beginnen, damit der <token> nicht unverschlüsselt übertragen wird
   (Ausnahme: localhost). Weiterleitungen (z.B. von http:// auf https://) werden nicht verfolgt.

