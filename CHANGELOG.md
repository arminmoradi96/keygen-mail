# Änderungen / Changelog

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
