# Keygen-Mail

POP3-Anfragen anhand von Betreff-Triggern bearbeiten und per SMTP beantworten.

**Version:** 1.0.6  
**System:** Debian 13 (trixie), Python 3, systemd, debconf  
**Status:** Quellcode aus dem zuletzt getesteten Debian-Paket rekonstruiert; auf GitHub veröffentlicht, nicht live getestet.

## Funktionen

- Python 3 und SMTP-Versand mit optionalem STARTTLS
- `Date`- und `Message-ID`-Header sowie konfigurierbarer Absendername
- Automatisierung über `keygen.timer` und `keygen.service`
- Konfiguration über Debian debconf (`dpkg-reconfigure keygen-mail`)

## Download und Installation

Fertiges Paket: [keygen-mail_1.0.6_all.deb](https://github.com/arminmoradi96/keygen-mail/releases/download/v1.0.6/keygen-mail_1.0.6_all.deb) aus dem [Release v1.0.6](https://github.com/arminmoradi96/keygen-mail/releases/tag/v1.0.6). Alle Versionen: [Releases](https://github.com/arminmoradi96/keygen-mail/releases).

```bash
wget https://github.com/arminmoradi96/keygen-mail/releases/download/v1.0.6/keygen-mail_1.0.6_all.deb
sudo apt install ./keygen-mail_1.0.6_all.deb
```

## Paket bauen

```bash
bash build-deb.sh
sudo apt install ./dist/keygen-mail_1.0.6_all.deb
```

Zum erneuten Einrichten:

```bash
sudo DEBIAN_FRONTEND=readline dpkg-reconfigure -plow keygen-mail
```

Testlauf und Protokoll:

```bash
sudo systemctl start keygen.service
sudo journalctl -u keygen.service -n 50 --no-pager -l
```

## Verhalten und Sicherheit

- Pro Lauf werden bis zu 20 Nachrichten verarbeitet, die älteste zuerst. Eine Nachricht wird erst nach erfolgreichem Versand der Antwort gelöscht.
- Automatische Nachrichten (Unzustellbarkeitsmeldungen, Abwesenheitsnotizen, Mailinglisten, eigene Adresse) werden ohne Antwort gelöscht. Antworten tragen `Auto-Submitted: auto-replied`. Das verhindert Mailschleifen.
- Optional: erlaubte Absender in `/etc/keygen-mail/allowed_senders.txt` eintragen (eine Adresse oder `@domain` pro Zeile; leer = alle erlaubt).
- Serverzertifikate werden bei POP3 und STARTTLS geprüft.
- Der Dienst läuft als eigener Systembenutzer `keygen-mail`, nicht als root. Das UMSKT-Programm und die Antwortdateien müssen für diesen Benutzer ausführbar bzw. lesbar sein. Deshalb nicht in `/home` ablegen (dort hat der Dienst keinen Zugriff), sondern z. B. UMSKT unter `/usr/local/bin/umskt` und Texte unter `/etc/keygen-mail/`.

## Zweck und rechtlicher Hinweis

Dieses Projekt ist für den Betrieb alter Windows-XP-Systeme gedacht, für die eine gültige Lizenz vorhanden ist, deren Aktivierung über die ursprünglichen Microsoft-Dienste aber nicht mehr möglich ist. Es ist kein Produkt von Microsoft und steht in keiner Verbindung zu Microsoft oder zum UMSKT-Projekt. Bitte nur im Rahmen der geltenden Lizenzbedingungen und Gesetze verwenden. Den Dienst nicht öffentlich für beliebige Absender betreiben, sondern über `allowed_senders.txt` einschränken.

*Purpose: operating legacy Windows XP systems with a valid licence whose original activation services are no longer available. Not affiliated with Microsoft or the UMSKT project. Use only in accordance with applicable licence terms and laws.*

## Quellcode

- `debian-package/usr/lib/`: Python-Anwendung
- `debian-package/usr/lib/systemd/system/`: systemd-Units
- `debian-package/DEBIAN/`: Paket-Metadaten und debconf-Installer
- `debian-package/etc/`: mitgelieferte Standarddateien, sofern vorhanden

## Voraussetzungen und Hinweise

Ein extern installiertes UMSKT-Programm wird vorausgesetzt. Es werden keine SMTP- oder POP3-Zugangsdaten im Repository veröffentlicht. Produktive Konfigurationen werden beim Installieren erzeugt und gehören nicht ins Git.

**Wichtig:** Die ursprünglichen Trigger, Link- und Antworttexte wurden für die Veröffentlichung durch neutrale Beispiele ersetzt. Bitte vor produktivem Einsatz eigene Werte einsetzen; die öffentliche Quellfassung ist deshalb nicht vollständig identisch mit dem bisherigen Paket.

## Lizenz

MIT-Lizenz, Copyright (c) 2026 arminmoradi96. Siehe [LICENSE](LICENSE). Externe Abhängigkeiten behalten ihre eigenen Lizenzbedingungen.

Projektidee / Project idea: arminmoradi96. Entwicklung mit Unterstützung von OpenAI ChatGPT und Anthropic Claude / Development assisted by OpenAI ChatGPT and Anthropic Claude.
