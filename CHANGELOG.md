# Änderungen / Changelog

## 1.0.6

- Fehler behoben: Ein Update hat die vorhandene Konfiguration mit veralteten, in debconf gespeicherten Werten überschrieben (z. B. falscher SMTP-Benutzer oder falsches Passwort). Jetzt werden vor jedem Update und bei `dpkg-reconfigure` die Werte aus der installierten Konfigurationsdatei übernommen. Die Datei auf dem Server gilt damit immer; `dpkg-reconfigure` zeigt die aktuellen Werte als Vorschlag. Passwörter werden nicht in debconf gespeichert; ein leeres Passwortfeld behält das vorhandene.

## 1.0.5

- Klare Fehlermeldung im Log, wenn der Dienstbenutzer das UMSKT-Programm oder eine Antwortdatei nicht erreichen kann (z. B. weil es unter `/home` liegt), mit Lösungshinweis statt nur „Permission denied“.
- Installation und Neukonfiguration warnen sofort, wenn das UMSKT-Programm oder eine in `triggers.txt` eingetragene Datei für den Dienstbenutzer nicht zugänglich ist.
- Doku: Programm und Texte nicht im Home-Verzeichnis ablegen, sondern z. B. unter `/usr/local/bin` bzw. `/etc/keygen-mail/`.

## 1.0.4

- Serverzertifikate werden bei POP3 und STARTTLS geprüft (vorher verschlüsselt, aber ungeprüft).
- Schutz vor Mailschleifen: keine Antwort auf Unzustellbarkeitsmeldungen, Abwesenheitsnotizen, Mailinglisten und die eigene Adresse; Antworten tragen `Auto-Submitted: auto-replied`.
- Alle wartenden Nachrichten werden abgearbeitet (bis 20 pro Lauf, älteste zuerst); unbrauchbare Nachrichten werden gelöscht statt die Warteschlange zu blockieren.
- Antworten enthalten `In-Reply-To` und `References`.
- Neue optionale Datei `/etc/keygen-mail/allowed_senders.txt`.
- Dienst läuft als Systembenutzer `keygen-mail` statt root, mit zusätzlicher systemd-Absicherung.
- Standard-Absendername jetzt „Keygen-Mail“; README.Debian aktualisiert.
- Build setzt Dateirechte selbst (Upload über die GitHub-Weboberfläche verliert Ausführungsrechte).

## 1.0.3

- Erste veröffentlichte Fassung.
