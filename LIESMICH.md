# [Climate Group Helper](https://github.com/bjrnptrsn/climate_group_helper) für Home Assistant

<p align="center">
  <a href="https://github.com/bjrnptrsn/climate_group_helper"><img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/icon@2x.png" alt="Climate Group Helper for Home Assistant logo" width="160"/></a>
</p>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Default-orange.svg" alt="HACS - Home Assistant Community Store"/></a>
  <a href="https://github.com/bjrnptrsn/climate_group_helper/releases"><img src="https://img.shields.io/github/v/release/bjrnptrsn/climate_group_helper" alt="Release"/></a>
  <a href="https://github.com/bjrnptrsn/climate_group_helper/stargazers"><img src="https://img.shields.io/github/stars/bjrnptrsn/climate_group_helper?style=flat" alt="GitHub-Sterne"/></a>
</p>

<p align="center">
  <a href="README.md">🇬🇧 English</a> · 🇩🇪 Deutsch
</p>

<p align="center">
  <strong>Die erweiterte Logikschicht für deine Home-Assistant-Klimageräte.</strong><br>
  Synchronisiere, automatisiere und korrigiere deine Thermostate — komplett über die Oberfläche eingerichtet.
</p>

<p align="center">
  🔗 <b>Geräte gruppieren</b> zu einem virtuellen Controller.<br>
  🌡️ <b>Ungenaue Sensoren korrigieren</b> mit externer Kalibrierung.<br>
  🔄 <b>Auf manuelle Änderungen reagieren</b> mit Mirror-, Lock-, Master- oder „Nur übernehmen“-Sync-Modi.<br>
  🪟 <b>Offene Fenster erkennen</b>, um das Heizen automatisch zu pausieren.<br>
  👤 <b>Anwesenheit automatisieren</b> mit Abwesenheits-Offsets und -Temperaturen.<br>
  📅 <b>Zeitplan-Automatisierung</b> über Schedule- und Kalender-Entitäten.<br>
  🎯 <b>Eigene Presets festlegen</b>, die die ganze Gruppe auf einmal einstellen.<br>
  🔥 <b>Temperatur boosten</b> für eine Weile, danach automatisch zurück.<br>
  🚧 <b>Einzelne Geräte isolieren</b>, solange eine Bedingung zutrifft.<br>
  🧩 <b>Heiz-/Kühlbereich oder Aus-Modus ergänzen</b> für Geräte, denen er fehlt, mit der Mitglieder-Vorlage.<br>
  ➕ <b>Die ganze Gruppe verschieben</b> mit einem einzigen Offset.<br>
  🎛️ <b>Dashboard-Karte inklusive</b> — zeigt, was die Gruppe gerade tut.
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/card_demo.png" alt="Climate-Group-Helper-Karte neben ihrem Editor" width="600"/>
</p>

<p align="center">
  ⭐ <b>Gefällt dir Climate Group Helper?</b> Ein <a href="https://github.com/bjrnptrsn/climate_group_helper">Stern auf GitHub</a> zeigt es — und hilft anderen, die Integration zu finden.
</p>

---

## Warum es das gibt
Klimasteuerung in Home Assistant kann unübersichtlich werden: TRVs messen am Heizkörper die falsche Temperatur, native Gruppen haben keine Synchronisation, und komplexe Automationen sind schwer zu pflegen.

**Climate Group Helper fungiert als intelligente "Logikschicht"** für dein Zuhause. Er umhüllt deine vorhandenen Geräte mit einem einzigen Controller, der das "Wenn dies, dann das"-Verhalten automatisch für dich übernimmt.

Er funktioniert mit jeder `climate.*`-Entität — mit einem einzelnen Thermostat genauso wie mit einer ganzen Gruppe.

## Schnellstart

| Schritt | Aktion |
| :--- | :--- |
| **1. Installieren** | Über den **Marketplace** (ab Home Assistant 2026.11) oder **HACS** (ältere Versionen) hinzufügen und Home Assistant neu starten. <br> [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bjrnptrsn&repository=climate_group_helper&category=integration) |
| **2. Hinzufügen** | Gehe zu *Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen*. |
| **3. Einrichten** | Gib deiner Gruppe einen Namen und wähle deine Thermostate (TRVs, Klimaanlagen, Heizungen — beliebig gemischt). |
| **4. Fertig!** | Du hast jetzt eine einzige Entität, die alles steuert. <br> *Tipp: Aktiviere **Erweiterte Funktionen** in den Optionen, um alle Features freizuschalten.* |

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/helper_selection.png" alt="Select Climate Group Helper in Home Assistant" width="400"/>
</p>
<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/setup_flow.png" alt="Configure Climate Group Helper" width="400"/>
</p>

<details>
<summary>Manuelle Installation (ohne Marketplace oder HACS)</summary>

1. Lade das [neueste Release](https://github.com/bjrnptrsn/climate_group_helper/releases) herunter.
2. Kopiere `custom_components/climate_group_helper` in deinen `custom_components`-Ordner.
3. **Home Assistant neu starten**.

</details>

---

## Inhaltsverzeichnis

- [Kernkonzept](#kernkonzept-die-einheitliche-grundlage)
  - [Einfacher Modus](#einfacher-modus-kernfunktionen)
- [Erweiterte Funktionen](#power-user-erweiterte-funktionen)
  - [Master-Gerät](#master-gerät)
  - [Externe Sensoren](#externe-sensoren)
  - [Geräte-Kalibrierung](#geräte-kalibrierung)
  - [Sync-Modi](#erweiterte-sync-modi)
  - [Fenstersteuerung](#fenstersteuerung)
  - [Anwesenheitssteuerung](#anwesenheitssteuerung)
  - [Zeitplan-Automatisierung](#zeitplan-automatisierung)
    - [Zeitplan-Meta-Keys](#zeitplan-konfiguration--meta-keys)
  - [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren)
  - [Geräte-Presets](#geräte-presets)
  - [Gruppen-Presets](#gruppen-presets)
  - [Mitglieder-Offsets](#mitglieder-offsets)
  - [Mitglieder-Isolation](#mitglieder-isolation)
  - [Mitglieder-Vorlage](#mitglieder-vorlage)
- [Verwaltungs-Entitäten (Schalter & Regler)](#verwaltungs-entitäten-schalter--regler)
  - [Hauptschalter](#hauptschalter)
  - [Gruppen-Offset](#gruppen-offset)
- [Dashboard-Karte](#dashboard-karte)
- [Was die Gruppe über sich selbst berichtet](#was-die-gruppe-über-sich-selbst-berichtet)
- [Konfigurationsoptionen](#konfigurationsoptionen)
- [Dienste](#dienste)
  - [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte)
- [Sicherung & Migration](#sicherung--migration)
- [Fehlerbehebung](#fehlerbehebung)

## Kernkonzept: Die einheitliche Grundlage

Der Climate Group Helper bietet eine zentrale, verlässliche Steuerung für deine Klimageräte. Er erstellt eine einheitliche Verwaltungsschicht, die dafür sorgt, dass deine Geräte als ein zusammenhängendes System zusammenarbeiten und gleichzeitig präzise Raumzustände liefern.

Wie die Funktionen zusammenspielen — wer entscheidet, was deine Geräte tun, was Vorrang hat, und warum die Gruppe manchmal etwas anderes anzeigt, als du eingestellt hast — erklärt [SO_FUNKTIONIERT_ES.md](SO_FUNKTIONIERT_ES.md). Fertige Einrichtungen für typische Situationen findest du in [BEISPIELE.md](BEISPIELE.md).

### Einfacher Modus (Kernfunktionen)

Diese Funktionen sind standardmäßig aktiv und bieten ein optimiertes "Plug & Play"-Erlebnis:

*   **Einheitliche Steuerung:** Ändere Einstellungen an der Gruppe, und alle Mitgliedsgeräte passen sich an. Kein Verwalten mehrerer Thermostate mehr einzeln.
*   **Intelligente Zustands-Aggregation:** Die Gruppe berechnet den **Durchschnitt** der Mitgliedswerte, um den tatsächlichen Raumzustand darzustellen (Mittelwert, Median, Minimum oder Maximum).
*   **HVAC-Strategie:** Intelligente Logik zur Bestimmung des Gruppenzustands (Normal, Aus-Priorität oder Auto).
*   **Rundung:** Zeigt die Zieltemperatur der Gruppe in Schritten von 0,5° oder 1° an, auch wenn der Durchschnitt der Geräte dazwischen liegt.

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/configuration_simple.png" alt="Climate Group Helper Simple Configuration Options Overview" width="400"/>
</p>

---

## Power User: Erweiterte Funktionen

Schöpfe das volle Potenzial deines Klimasystems aus. Neue Gruppen starten im einfachen Modus; diese speziellen Funktionen werden durch Umschalten von **Erweiterte Funktionen** in der Gruppenkonfiguration aktiviert. Ein Zurückschalten in den einfachen Modus blendet diese Optionen aus und versetzt die Funktionen in den **Ruhezustand** — sie stoppen funktional, aber deine Konfiguration bleibt erhalten und wird beim Zurückschalten wiederhergestellt.

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/configuration_advanced.png" alt="Climate Group Helper Advanced Configuration Options Overview" width="400"/>
</p>

### Master-Gerät

Bestimme ein einzelnes Klima-Mitglied als **Referenzpunkt** oder **Anführer** der Gruppe. Er wird im Abschnitt **Mitglieder & Modi** festgelegt und erfordert **Erweiterte Funktionen** — einmal gesetzt, schaltet er zusätzliche Optionen in mehreren Abschnitten frei (Sync-Modus sowie Temperatur-/Feuchtigkeits-Mittelung).

*   **Zentralisierte Zielanzeige:** Zeigt die Zieleinstellungen des Masters (Temperatur, Luftfeuchtigkeit) als angezeigtes Ziel der Gruppe an, statt berechneter Durchschnitte über alle Mitglieder. Dies betrifft nur die Anzeige des Gruppenzustands — es steuert oder synchronisiert keine Mitglieder (nutze dafür **Sync-Modus: Master/Lock**).
*   **Hierarchische Synchronisation (Master/Lock):** Aktiviert einen "Folge dem Anführer"-Sync-Modus: Die Gruppe folgt Änderungen am Master und setzt Änderungen an anderen Geräten zurück. Siehe [Sync-Modi](#erweiterte-sync-modi).

### Externe Sensoren

Nutze **einen oder mehrere externe Sensoren** für Temperatur und Luftfeuchtigkeit. Die Gruppe verwendet dann deren Messwerte statt der Werte ihrer Mitglieder.

### Geräte-Kalibrierung

Schreibe den externen Sensorwert zurück in deine TRVs, um deren interne Temperaturmessung zu korrigieren.

*   **Modi:** Absolut (Standard) schreibt den Sensorwert selbst, Skaliert denselben Wert mal 100 (für Danfoss Ally). Offset schreibt die Differenz zwischen dem Sensor und der eigenen Messung des Geräts. Zu welchem Mitglied eine Entität gehört, erkennt die Gruppe selbst; findet sie keines, nimmt sie den Durchschnitt der Gruppe.
*   **Invertierter Offset:** Für Geräte, die bei einem höheren Offset eine *niedrigere* Temperatur melden, wählst du sie unter **Invertierte Offset-Ziele** aus — der Offset wird dann mit umgekehrtem Vorzeichen geschrieben.
*   **Heartbeat:** Sendet den Kalibrierungswert periodisch erneut, um Sensor-Timeouts bei Zigbee-Geräten zu vermeiden.
*   **Ausgeschaltete Mitglieder ignorieren:** Verhindert das Senden von Kalibrierungs-Updates an TRVs, die aktuell `aus` sind, und schont so den Akku bei drahtlosen Geräten.

### Erweiterte Sync-Modi

Steuert, was passiert, wenn ein Mitgliedsgerät direkt geändert wird (z. B. über seine eigene App oder physische Tasten) — nicht wenn du die Gruppe selbst steuerst.

Du wählst einen **Sync-Modus** und die **Sync-Attribute**, etwa HVAC-Modus, Temperatur oder Preset. Was mit einer Änderung am Gerät passiert, hängt davon ab, ob das geänderte Attribut ausgewählt ist:

| Sync-Modus | Sync-Attribut ausgewählt | Sync-Attribut nicht ausgewählt |
|---|---|---|
| **Deaktiviert** | wird ignoriert | wird ignoriert |
| **Mirror** | wird auf alle Geräte gespiegelt | wird ignoriert |
| **Lock** | wird zurückgesetzt | wird ignoriert |
| **Mirror/Lock** | wird auf alle Geräte gespiegelt | wird zurückgesetzt |
| **Master/Lock** | am **Master-Gerät**: wird auf alle Geräte gespiegelt<br>an jedem anderen Gerät: wird zurückgesetzt | wird ignoriert |
| **Nur übernehmen** | wird von der Gruppe übernommen, die anderen Geräte bleiben, wie sie sind | wird ignoriert |

*   **Ignoriert** heißt: Die Änderung bleibt am Gerät, bis die Gruppe das nächste Mal ihre eigenen Einstellungen sendet, etwa beim nächsten Zeitblock.
*   **Ein Gerät auszuschalten** gilt als Änderung des HVAC-Modus: Bei **Mirror** geht die ganze Gruppe aus, bei **Lock** wird das Gerät wieder eingeschaltet. Willst du das nicht, aktiviere [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren). Bei **Nur übernehmen** geht die Gruppe auch ohne diese Option erst aus, wenn kein Gerät mehr läuft.

Einige Fälle folgen nicht dem Sync-Modus, etwa eine Änderung bei offenem Fenster. Sie stehen in [SO_FUNKTIONIERT_ES.md](SO_FUNKTIONIERT_ES.md#wenn-jemand-ein-gerät-direkt-ändert).

### Fenstersteuerung

Schaltet die Geräte aus, solange ein Fenster oder eine Tür offen ist, oder stellt sie auf eine feste Temperatur, etwa als Frostschutz (**Aktion bei offenem Fenster**). Nach dem Schließen bekommen sie wieder den Zielzustand der Gruppe. Als Sensoren eignen sich Binärsensoren, `input_boolean`-Helfer und Cover-Entitäten.

Was Befehle an die Gruppe bei offenem Fenster bewirken und was gilt, wenn zugleich niemand zu Hause ist, steht in [SO_FUNKTIONIERT_ES.md](SO_FUNKTIONIERT_ES.md#was-vorübergehend-vorrang-hat).

*   **Raum- und Zonensensor:** Ein Raumsensor löst schnell aus, ein Zonensensor, etwa für die ganze Etage, erst später. Nutzt du beide, **muss der Zonensensor den Raumsensor enthalten** (nimm den Raumsensor in die Zonen-Gruppe auf). Sonst gelten die eingestellten Verzögerungen nicht mehr.
*   **Verzögerungen:** Für das Öffnen (Raum und Zone) und das Schließen getrennt einstellbar.
*   **Wiederherstellung beim Fensterschließen:** **Gesamter Zielzustand** (Standard) sendet alles. **Nur die geänderte Einstellung** sendet nur, was die Aktion bei offenem Fenster geändert hat: den Modus oder die Temperatur. Was der Zeitplan oder eine übernommene Geräteänderung inzwischen sonst geändert hat, bekommen die Geräte dann erst, wenn der Zielzustand das nächste Mal gesendet wird. Nach einem Befehl an die Gruppe wird immer der gesamte Zielzustand gesendet.
*   **Manuelle Änderungen übernehmen:** Übernimmt Änderungen, die bei offenem Fenster **direkt an einem Gerät** gemacht werden, in den Zielzustand. Welche Änderungen zählen, entscheidet der [Sync-Modus](#erweiterte-sync-modi). Sie wirken erst nach dem Schließen. Ist die Option aus (Standard), werden sie verworfen.

### Anwesenheitssteuerung

Stellt die Geräte auf einen Abwesenheitswert, solange niemand da ist. Als Sensoren eignen sich `binary_sensor`, `input_boolean`, `calendar`, `device_tracker` und `person`. Es reicht, wenn **irgendein** Sensor Anwesenheit meldet. Personen und Device Tracker kannst du auf bestimmte **Zonen** beschränken, etwa „Zuhause“. Für das Verlassen und die Rückkehr lässt sich je eine Verzögerung einstellen.

Die **Abwesenheits-Aktion** legt fest, was die Geräte bekommen:

*   **Ausschalten** (Standard): Alle Geräte gehen aus.
*   **Abwesenheits-Versatz:** Die Zieltemperatur der Gruppe, verschoben um einen festen Wert (z. B. −2 °C). Ändert sich das Ziel während der Abwesenheit, etwa durch den Zeitplan, ändert sich der Abwesenheitswert mit.
*   **Abwesenheits-Temperatur (fest):** Eine feste Temperatur.
*   **Abwesenheits-Temperatur (Grenze):** Beim Heizen gilt die niedrigere von Zieltemperatur und Abwesenheits-Temperatur, beim Kühlen die höhere. Ein niedrigeres Nachtziel bleibt also, wie es ist. In allen anderen Modi gilt die Abwesenheits-Temperatur.
*   **Abwesenheits-Preset:** Ein [Gruppen-Preset](#gruppen-presets) gilt für alle Geräte, ein Geräte-Preset nur für die Geräte, die es kennen.

Bei der Rückkehr bekommen alle Geräte wieder den Zielzustand der Gruppe. Was Befehle an die Gruppe während der Abwesenheit bewirken und was gilt, wenn zugleich ein Fenster offen ist, steht in [SO_FUNKTIONIERT_ES.md](SO_FUNKTIONIERT_ES.md#was-vorübergehend-vorrang-hat). Bereits ausgeschaltete Geräte lässt die Gruppe auf Wunsch in Ruhe, siehe [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren).

### Zeitplan-Automatisierung

Integriere native HA-`schedule`- oder `calendar`-Helfer, um deine Klimaeinstellungen pro Zeitblock zu automatisieren. Du kannst Temperatur und HVAC-Modus direkt in den Daten des Zeitplans festlegen, und die Gruppe handhabt Übergänge intelligent: Wenn eine Zeitplanänderung eintritt, während die **Fenstersteuerung** aktiv ist (z. B. die Heizung pausiert ist), wird das neue Ziel sofort angewendet, sobald alles geschlossen ist (mit **Gesamter Zielzustand**, dem Standard für die Wiederherstellung beim Fensterschließen).

Zeitpläne können per Dienst live umgeschaltet werden (z. B. für "Urlaub"- oder "Gäste"-Modi), siehe [`set_schedule_entity`](#climate_group_helperset_schedule_entity).

*   **Kalender-Unterstützung:** `calendar.*`-Entitäten funktionieren genauso wie `schedule.*`-Entitäten. Die Zeitblock-Daten werden aus dem **Beschreibungsfeld** jedes Ereignisses gelesen, im selben `key: value`-YAML-Format wie die zusätzlichen Zeitplan-Daten. Siehe [Zeitplan-Konfiguration & Meta-Keys](#zeitplan-konfiguration--meta-keys) für Details.
*   **Bypass-Ebene:** Eine zweite `schedule.*`- oder `calendar.*`-Entität kann als **Prioritätsebene** über deinem Haupt-Zeitplan fungieren. Ist ein Bypass-Zeitblock aktiv, überschreiben dessen Attribute den Haupt-Zeitblock (Bypass gewinnt bei Konflikten).
*   **Fallback bei inaktivem Zeitplan:** Ein optionaler Zustand (z. B. Nachtabsenkung oder Ausschalten), der außerhalb der aktiven Zeitblöcke für den Haupt-Zeitplan einspringt — lückenlose 24/7-Zeitpläne sind damit unnötig. Die Bypass-Ebene arbeitet unverändert weiter und überschreibt ihn, solange sie aktiv ist. Siehe [Fallback bei inaktivem Zeitplan](#fallback-bei-inaktivem-zeitplan).
*   **Per Dienst geänderte Werte beibehalten (Zeitplan):** Behält einen per Dienst gesetzten Haupt-Zeitplan, Bypass, Fallback-Zustand oder eine per Dienst gesetzte manuelle Haltezeit über einen Neustart hinweg. Siehe [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).
*   **Aus-Status der Mitglieder respektieren (Zeitplan):** Lässt ausgeschaltete Geräte in Ruhe. Siehe [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren).
*   **Manuelle Haltezeit:** Eine manuelle Änderung an der Gruppe — jede Einstellung, auch eine, die der Sync-Modus von einem Gerät übernimmt — hält für eine konfigurierbare Dauer, danach übernimmt der Zeitplan wieder mit dem *dann* aktuellen Zeitblock. Eine Dauer von `0` deaktiviert die Haltezeit — deine Änderung bleibt dann bis zum Beginn des nächsten Zeitblocks bestehen. Setzt du den Zeitplan mit dem Reset-Dienst zurück, endet eine laufende Haltezeit vorzeitig. Die Dauer lässt sich auch per Dienst ändern, siehe [`set_schedule_hold_duration`](#climate_group_helperset_schedule_hold_duration).

### Zeitplan-Konfiguration & Meta-Keys

#### Verwendung eines Zeitplan-Helfers

1. Erstelle einen **Zeitplan-Helfer** in Home Assistant (Einstellungen > Geräte & Dienste > Helfer).
2. Öffne den Zeitplan und füge deine Zeitblöcke hinzu.
3. **Wichtig:** Jeder Zeitblock benötigt **zusätzliche Daten**, um der Gruppe mitzuteilen, was zu tun ist.
   - Klicke auf einen Zeitblock, um ihn zu bearbeiten.
   - Klappe **Erweiterte Einstellungen** aus.
   - Trage den gewünschten Zustand in das Feld **Zusätzliche Daten** ein.

**Beispiel (Zusätzliche Daten für einen einzelnen Zeitblock):**
```yaml
hvac_mode: heat
temperature: 21.5
```

#### Verwendung einer Kalender-Entität

Jede `calendar.*`-Entität funktioniert — auch Kalender, die über Integrationen wie Google Calendar, Apple Calendar oder Nextcloud importiert wurden. Die Zeitblock-Daten werden aus dem **Beschreibungsfeld** jedes Ereignisses gelesen.

> [!IMPORTANT]
> Das **Beschreibungsfeld** darf **ausschließlich** gültiges YAML enthalten. Jeder andere Text (z. B. eine reine Textbeschreibung des Ereignisses) führt dazu, dass das Ereignis übersprungen wird. Halte das Beschreibungsfeld ausschließlich für die Zeitblock-Daten frei.

**Beispiel (Kalender-Ereignisbeschreibung):**
```yaml
hvac_mode: heat
temperature: 21.5
```

Du kannst jedes Klima-Attribut oder jeden Meta-Key sowohl in Zeitplan- als auch in Kalender-Zeitblöcken verwenden — das Format ist identisch.

Du kannst Attribute weglassen, die du nicht brauchst — verwende z. B. nur `hvac_mode: off` für einen Zeitblock, der die Heizung ausschaltet.

**Unterstützte Klima-Attribute:**

| Attribut | Beispielwert | Hinweise |
|---|---|---|
| `hvac_mode` | `heat`, `cool`, `off` | Abhängig von deinen Geräten |
| `temperature` | `21.5` | Einzelner Sollwert |
| `target_temp_low` | `19.0` | Untere Grenze (Doppel-Sollwert) |
| `target_temp_high` | `24.0` | Obere Grenze (Doppel-Sollwert) |
| `humidity` | `50` | Ziel-Luftfeuchtigkeit (%) |
| `preset_mode` | `eco`, `comfort` | Geräteabhängig, oder ein [Gruppen-Preset](#gruppen-presets) |
| `fan_mode` | `auto`, `high` | Geräteabhängig |
| `swing_mode` | `on`, `off` | Geräteabhängig |
| `swing_horizontal_mode` | `on`, `off` | Geräteabhängig |

**Zeitplan-Meta-Keys** — diese steuern die Gruppe selbst statt ihre Mitglieder und sind für die gesamte Dauer des Zeitblocks aktiv:

| Key | Mögliche Werte | Beispiel | Effekt |
|---|---|---|---|
| `group_offset` | Float −5,0 … 5,0 | `group_offset: 1.5` | Setzt vorübergehend den **Gruppen-Offset** für die Dauer des Zeitblocks. Bewegst du den Offset-Regler manuell, während dieser Zeitblock aktiv ist, übernimmt dein Wert die Kontrolle und das Zurücksetzen am Zeitblock-Ende wird übersprungen. |
| `sync_mode` | `disabled`, `lock`, `mirror`, `mirror_lock`, `master_lock`, `adopt_only` | `sync_mode: disabled` | Überschreibt vorübergehend den konfigurierten **Sync-Modus** für die Dauer des Zeitblocks. Nützlich für Zeitblöcke, in denen Mitglieder in Ruhe gelassen werden sollen (z. B. ein "Schlaf"-Zeitblock, in dem manuelle Anpassungen erlaubt sind). |
| `sync_attributes` | Beliebige Teilmenge von: `hvac_mode`, `temperature`, `target_temp_low`, `target_temp_high`, `humidity`, `fan_mode`, `preset_mode`, `swing_mode`, `swing_horizontal_mode` | `sync_attributes: [hvac_mode]` | Überschreibt vorübergehend, welche **Sync-Attribute** für die Dauer des Zeitblocks synchronisiert werden. Nützlich für Zeitblöcke, in denen nur der Modus synchronisiert, aber die Temperatur den Mitgliedern selbst überlassen werden soll. Wird bei Zeitblock-Ende auf die konfigurierten Sync-Attribute zurückgesetzt. |
| `turn_off` | `true` / `false` | `turn_off: true` | Expliziter Zwei-Zustands-Auslöser: `true` sperrt die Gruppe mit der eingestellten **Aktion des Hauptschalters** (entspricht dem Ausschalten des **Hauptschalters**). `false` stellt alle Mitglieder wieder her (entspricht dem Wiedereinschalten des **Hauptschalters**). Ein Zeitblock ohne `turn_off` hat keine Auswirkung auf den aktuellen Zustand. Der Hauptschalter und dieser Meta-Key sind gleichwertige, austauschbare Steuerungen für dieselbe Sperre — wer zuletzt handelt, gewinnt. Du kannst also den Hauptschalter jederzeit in der UI wieder einschalten, auch während ein `turn_off: true`-Zeitblock aktiv ist, und ein späterer `turn_off: false`-Zeitblock löst ebenso eine Sperre, die du manuell über den Hauptschalter gesetzt hast. |
| `window_mode` | `disabled` | `window_mode: disabled` | Pausiert die **Fenstersteuerung** für die Dauer des Zeitblocks — ein offenes Fenster schaltet die Heizung nicht mehr aus. Steht ein Fenster beim Start des Zeitblocks bereits offen, geht die Heizung wieder an. |
| `presence_mode` | `disabled`, `away` | `presence_mode: disabled` | Pausiert die **Anwesenheitssteuerung** für die Dauer des Zeitblocks. `disabled` lässt die Heizung laufen, unabhängig davon, was die Sensoren melden (Gäste, Vorheizen); `away` erzwingt für den gesamten Zeitblock das Abwesenheitsverhalten, ebenfalls unabhängig von den Sensoren (Urlaub). |
| `calibration_mode` | `disabled` | `calibration_mode: disabled` | Pausiert die **Kalibrierung** für die Dauer des Zeitblocks — es werden keine Kalibrierwerte an die Geräte geschrieben. Am Zeitblock-Ende wird der aktuelle Wert einmal geschrieben, damit die Geräte wieder aktuell sind. |
| `isolation_bypass` | `all`, eine Regelnummer oder eine Liste davon | `isolation_bypass: 2` | Pausiert die genannten Regeln der **Mitglieder-Isolation** für die Dauer des Zeitblocks, sodass deren Geräte mitheizen. Die Regeln sind nach ihrer Position in den Einstellungen nummeriert (1–4); `all` pausiert alle Regeln. |

Die letzten vier Keys **pausieren** eine Funktion, die in den Einstellungen eingeschaltet ist. Nur `presence_mode: away` wirkt auch bei ausgeschalteter **Anwesenheitssteuerung**: Es erzwingt das Abwesenheitsverhalten. Endet der Zeitblock, gilt wieder, was die Sensoren dann melden: Ist das Fenster noch offen, geht die Heizung wieder aus. Ist der Raum noch leer, beginnt das Abwesenheitsverhalten.

**Beispiel — Nacht-Zeitblock, der alles ausschaltet:**
```yaml
turn_off: true
```

**Beispiel — Komfort-Zeitblock, der alle Räume um 1,5 °C über den Preset-Sollwert anhebt und lokale Anpassungen erlaubt:**
```yaml
preset_mode: comfort
group_offset: 1.5
sync_mode: disabled
```
Die Gruppe läuft normalerweise im Lock-Modus. Während dieses Zeitblocks erlaubt `sync_mode: disabled` den Bewohnern, ihr eigenes Gerät anzupassen, ohne zurückgesetzt zu werden — nützlich, wenn Komfortpräferenzen variieren.

#### Fallback bei inaktivem Zeitplan

Konfiguriere einen optionalen Fallback-Zustand in YAML unter den Einstellungen der Gruppe (**Zeitplan-Automatisierung** > **Fallback-Zustand bei inaktivem Haupt-Zeitplan / Kalender (YAML)**). Dieser Zustand wird automatisch angewendet, wenn der Zeitplan aus ist oder kein Kalenderereignis aktiv ist — ganz ohne lückenlose 24/7-Zeitpläne. Er verwendet dasselbe Format wie ein Zeitblock.

**Beispiel (Fallback bei inaktivem Zeitplan — z. B. Nachtabsenkung):**
```yaml
hvac_mode: heat
temperature: 17.0
```

Um die Gruppe außerhalb der aktiven Zeitblöcke auszuschalten, setze hier `hvac_mode: off`, nicht den Meta-Key `turn_off`. `turn_off: true` schaltet den Hauptschalter aus, und der bleibt aus, bis ein Zeitblock `turn_off: false` setzt oder du ihn wieder einschaltest. Bis dahin erreicht kein Heiz-Zeitblock die Geräte.

### Aus-Status der Mitglieder respektieren

Schaltest du ein einzelnes Gerät selbst aus, etwa den Heizkörper in einem unbenutzten Zimmer, schaltet der nächste automatische Befehl es wieder ein, oder der Sync-Modus schaltet die anderen Geräte mit aus. Drei Optionen verhindern das und lassen ausgeschaltete Geräte in Ruhe:

| Option | Gilt für |
|---|---|
| **Aus-Status der Mitglieder respektieren (Sync)** | den [Sync-Modus](#erweiterte-sync-modi). Er schaltet weder das Gerät wieder ein noch die anderen mit aus. |
| **Aus-Status der Mitglieder respektieren (Zeitplan)** | den Zeitplan, auch für Bypass und Fallback-Zustand. |
| **Aus-Status der Mitglieder respektieren (Anwesenheit)** | das Verlassen, die Rückkehr oder beides, je nach Auswahl. Die Option wirkt nicht, wenn die Abwesenheits-Aktion die Geräte selbst ausschaltet, etwa **Ausschalten** oder ein Gruppen-Preset mit `hvac_mode: off`: Dann schaltet die Gruppe bei der Rückkehr alle wieder ein. |

**Wenn alle Geräte aus sind**

*   **Sync:** Schaltest du das letzte noch laufende Gerät aus, geht auch die Gruppe aus.
*   **Zeitplan:** Der nächste Zeitblock, der heizt oder kühlt, schaltet die Geräte wieder ein. Sonst käme die Gruppe nach einem Zeitblock, der sie ausschaltet, nicht wieder in Gang.
*   **Anwesenheit:** Die Geräte bleiben aus.

Alle anderen Befehle erreichen ein ausgeschaltetes Gerät weiterhin und können es wieder einschalten: ein Befehl an die Gruppe, das Schließen eines Fensters oder das Ende eines Boosts.

### Geräte-Presets

Ein Preset, das die Geräte selbst anbieten (etwa `eco` oder `away`), wird an die Geräte weitergereicht, die es kennen, und jedes nimmt dafür seine eigene Temperatur — unterschiedlich eingestellte Geräte laufen auf unterschiedlichen Temperaturen. Für eine Temperatur auf allen Geräten nutze ein [Gruppen-Preset](#gruppen-presets) mit demselben Namen.

*   Solange ein Geräte-Preset läuft, schickt die Gruppe den Geräten darin ihre Zieltemperatur nicht. Geräte ohne das Preset behalten die Temperatur der Gruppe.
*   Eine Temperatur an der Gruppe beendet das Preset; „Keine“ holt die Temperatur der Gruppe zurück.
*   Presets, die für Anwesenheit oder manuelle Steuerung stehen, etwa Tados „Home“ und „Away“ oder „Manual“, besser nicht über die Gruppe wählen.

### Gruppen-Presets

Ein Gruppen-Preset ist ein Name mit einem Satz Werte, zum Beispiel `eco` mit 17 °C. Wählst du es an der Gruppe aus, gelten seine Werte sofort für alle Mitglieder. Deine Presets legst du als YAML in den Einstellungen der Gruppe fest; ein Preset kann dieselben [Klima-Attribute](#zeitplan-konfiguration--meta-keys) setzen wie ein Zeitblock, aber kein anderes Preset auswählen.

**Beispiel (Gruppen-Presets Konfiguration):**
```yaml
eco:
  temperature: 17.0
  hvac_mode: heat
comfort:
  temperature: 21.0
  hvac_mode: heat
ventilate:
  hvac_mode: off
```

Ein Preset setzt nur, was es auflistet: `ventilate` schaltet die Geräte aus und lässt die Zieltemperatur unverändert.

**Ein Preset verlassen**

*   **„Keine“ auswählen** beendet das Preset. Temperatur und Modi, die es gesetzt hat, bleiben, bis etwas sie ändert.
*   **Einen Wert ändern, den das Preset setzt,** beendet es ebenfalls — egal ob du ihn an der Gruppe änderst, ein Zeitblock es tut oder der Sync-Modus ihn von einem Gerät übernimmt. Änderst du etwas anderes, bleibt das Preset ausgewählt.

**Gleicher Name wie ein Geräte-Preset**

Bietet ein Gerät ein Preset mit demselben Namen an, gilt das Gruppen-Preset, und die Version des Geräts wird nie gesendet. Wechselt das Gerät von sich aus in dieses Preset und übernimmt der Sync-Modus die Änderung, wechselt die Gruppe in ihr Gruppen-Preset. Die Einstellungsseite warnt dich bei einem gemeinsamen Namen.

**Meta-Keys in einem Preset**

Ein Preset kann auch die [Meta-Keys](#zeitplan-konfiguration--meta-keys) eines Zeitblocks tragen, zum Beispiel um eine Funktion zu pausieren. Sie gelten, solange das Preset ausgewählt ist:

```yaml
guest:
  temperature: 21.5
  presence_mode: disabled   # die Heizung bleibt an, auch wenn die Sensoren niemanden melden
shower:
  temperature: 23.0
  isolation_bypass: 2       # der Handtuchheizkörper aus der zweiten Isolationsregel heizt mit
```

*   Ein Preset darf auch nur aus Meta-Keys bestehen.
*   Setzen das Preset und der aktuelle Zeitblock denselben Meta-Key, gilt der Wert des Presets. Der Wert des Zeitblocks übernimmt, sobald du das Preset verlässt.
*   `turn_off` gibt es in Presets nicht. Der Hauptschalter bleibt dir und dem Zeitplan vorbehalten.

**Presets aus einer Automatisierung**

Presets lassen sich auch mit dem Dienst [`set_group_preset`](#climate_group_helperset_group_preset) setzen, zum Beispiel mit Temperaturen von einem Dashboard-Schieberegler (siehe [Beispiel 10](BEISPIELE.md#10-sollwerte-über-einen-dashboard-schieberegler) und [Beispiel 11](BEISPIELE.md#11-zeitplan-als-einaus-schieberegler-für-die-temperaturen)). Sie funktionieren genauso, erscheinen aber nicht in den Einstellungen; siehe [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte). Sollen die Temperaturen stattdessen aus einem separaten Thermostat kommen, siehe [Beispiel 9](BEISPIELE.md#9-presets-über-ein-master-thermostat).

### Mitglieder-Offsets

Wende dauerhafte individuelle Offsets (±20 °C) auf jedes Gruppenmitglied an, um physische Raumunterschiede auszugleichen. Die Gruppe berücksichtigt diese Offsets intelligent bei Mittelung und Synchronisation: Ist die Gruppe z. B. auf 21 °C gesetzt, erhält ein Schlafzimmer mit −1 °C-Offset 20 °C, während das Wohnzimmer (+0,5 °C) 21,5 °C erhält. Deine logische Einstellung bleibt konsistent bei 21 °C über alle Gruppenoberflächen hinweg.

*   **Mitglieder-Offset korrigieren:** Zieht Mitglieder-Offsets vor der Mittelung ab, um den logischen Sollwert des Raums anstelle des rohen physischen Durchschnitts anzuzeigen.

### Mitglieder-Isolation

Nimmt einzelne Geräte vorübergehend aus der Gruppe heraus. Ein isoliertes Gerät zählt bei den Messwerten nicht mit und bekommt keine Befehle der Gruppe. Endet die Isolation, gehört es wieder dazu und bekommt den Zielzustand der Gruppe. Mindestens ein Gerät bleibt immer in der Gruppe.

Du kannst **bis zu 4 Regeln** anlegen, jede für andere Geräte. Der **Trigger-Typ** legt fest, wann eine Regel greift:

*   **Binärer Sensor:** solange ein Sensor `on` meldet, z. B. ein Vorhangsensor.
*   **HVAC-Modus:** solange die Gruppe auf einen der gewählten Modi gestellt ist.
*   **Mitglied aus:** wenn jemand ein Gerät von Hand ausschaltet, bis es wieder eingeschaltet wird. Die Regel gilt für jedes Gerät einzeln.

Bei den ersten beiden kannst du Verzögerungen einstellen, und die **Isolationsaktion** bestimmt, was das Gerät beim Isolieren bekommt: einen HVAC-Modus (Standard: `off`) oder ein Preset. Das Preset ist für Geräte ohne Aus-Modus gedacht, z. B. `building_protection` bei einer KNX-Fußbodenheizung. Bei **Mitglied aus** ist beides ohne Wirkung, denn das Gerät ist schon aus.

**Beispiel:** In einem Raum mit Heizkörper und Klimaanlage isoliert eine Regel die Klimaanlage, wenn die Gruppe heizt, und eine zweite den Heizkörper, wenn sie kühlt. Siehe [Beispiel 19](BEISPIELE.md#19-gemischt-heizkörper--klimaanlage-ein-gerät-pro-modus).

### Mitglieder-Vorlage

Eine **Mitglieder-Vorlage** erweitert Geräte um etwas, das sie selbst nicht anbieten: einen Heiz-/Kühlbereich oder einen Aus-Modus. Die Gruppe und alle ihre Funktionen behandeln ein solches Gerät dann so, als könnte es das. Das Gerät selbst wird nicht verändert.

#### Bereichsvorlage

Manche Geräte können heizen und kühlen, kennen aber nur eine einzige Zieltemperatur, andere können nur heizen oder nur kühlen. Mit der Bereichsvorlage (**Bereichsvorlage aktivieren**) bietet die Gruppe trotzdem **Heizen/Kühlen** mit einer unteren und einer oberen Temperatur an. Sie schaltet jedes dieser Geräte nach der Temperatur, die es selbst meldet:

| Das Gerät meldet | Es bekommt |
|---|---|
| weniger als die untere Temperatur | Heizen, eingestellt auf die untere Temperatur |
| mehr als die obere Temperatur | Kühlen, eingestellt auf die obere Temperatur |
| etwas dazwischen (das Totband) | die **Deadband-Aktion** |

Ein Gerät, das nicht heizen oder kühlen kann, wenn es das müsste, bekommt ebenfalls die Deadband-Aktion.

*   **Deadband-Aktion:** **Keine** (Standard), **Ausschalten** oder **Nur Lüftung**. Bei **Keine** behält das Gerät seinen Modus; heizt oder kühlt es noch, bleibt es auf die untere oder obere Temperatur eingestellt.
*   **Im Totband entfeuchten:** Liegt die Temperatur im Totband, schaltet die Gruppe Geräte auf **Trocknen** (oder **Nur Lüftung**), wenn die Luftfeuchtigkeit über der Zielfeuchtigkeit liegt. Heizen und Kühlen haben immer Vorrang. Eine Hysterese und eine einstellbare Verzögerung verhindern ständiges Hin- und Herschalten. Dafür braucht die Gruppe einen Feuchtigkeitssensor oder ein Mitglied, das die Luftfeuchtigkeit misst; ohne beides bietet sie keine Zielfeuchtigkeit an.
*   **Welche Geräte erfasst werden:** automatisch alle Mitglieder ohne eigenen Modus Heizen/Kühlen. Die anderen bleiben, wie sie sind. So kann auch eine Gruppe nur aus reinen Heiz- und Kühlgeräten Heizen/Kühlen anbieten.
*   **Bedingtes Heizen/Kühlen:** Optional bietet die Gruppe Heizen/Kühlen nur an, solange mindestens ein erreichbares Mitglied heizen und eines kühlen kann, etwa wenn eine saisonale Klimaanlage offline ist.
*   **Erfasste Geräte folgen der Gruppe:** Ein Modus oder eine Temperatur, die du von Hand an einem erfassten Gerät änderst, wird zurückgesetzt, unabhängig vom Sync-Modus. Ändere stattdessen den Bereich an der Gruppe.

#### Aus-Vorlage

Manche Heizgeräte — darunter viele Heizkörperthermostate — haben gar keinen Aus-Modus. Von sich aus ignorieren sie jedes „aus“ der Gruppe und heizen weiter: wenn du die Gruppe ausschaltest, beim Hauptschalter, bei offenem Fenster, bei Abwesenheit oder in einem Zeitblock mit „aus“. Mit der **Aus-Vorlage** (**Aus-Vorlage aktivieren**) schaltet die Gruppe ein solches Heizgerät aus, indem sie es auf Heizen mit seiner eigenen Minimaltemperatur stellt — auch aus Auto, Lüften oder Trocknen.

*   **Minimaltemperatur heißt aus.** Ein Heizgerät, das auf Heizen mit seiner Minimaltemperatur steht, wird als aus angezeigt und behandelt, egal wie es dorthin kam. Auch ein Zeitblock für Frostschutz auf der Minimaltemperatur oder eine so niedrige Fenster- oder Abwesenheitstemperatur stellt es „aus“: Die Gruppe zeigt dann „aus“, und die Optionen, die ausgeschaltete Geräte in Ruhe lassen, gelten auch für dieses Gerät. Das gilt nicht, solange die Gruppe über die Bereichsvorlage in Heizen/Kühlen läuft.
*   **Hohe Minimaltemperaturen:** Bei einem Gerät mit hoher Minimaltemperatur (etwa einer Fußbodenheizung) heißt „aus“, diese Minimaltemperatur zu halten.
*   **Änderungen im Aus:** Eine Temperatur, die du bei ausgeschalteter Gruppe einstellst, bleibt gespeichert und kommt beim Einschalten an — sofort gesendet würde sie das Heizgerät wecken.
*   **Temperaturanzeige:** Werden ausgeschaltete Geräte aus der Temperatur der Gruppe herausgenommen, gilt das auch für diese Heizgeräte (nicht im Heizen/Kühlen über die Bereichsvorlage).
*   **Nur Heizgeräte:** Geräte, die kühlen können, sind nicht erfasst. Geräte mit Aus-Modus werden wie gewohnt ausgeschaltet — für sie ist **Min. Temp bei 'Aus'** die passende Option.
*   **„Aus“ im Angebot:** Die Gruppe bietet **Aus** nur an, wenn mindestens eines ihrer Geräte ausschalten kann. Eine Gruppe nur aus Heizgeräten ohne Aus-Modus bietet es an, sobald diese Option aktiv ist.

## Verwaltungs-Entitäten (Schalter & Regler)

Neben der Haupt-Klima-Entität erstellt die Integration zusätzliche Helfer-Entitäten, die direkte Steuerungspunkte für deine Dashboards und Automationen bieten.

### Hauptschalter

Eine `switch`-Entität, mit der du **die gesamte Gruppe anhältst**, z. B. im Sommer, bei längerer Abwesenheit oder wenn du einen Raum vorübergehend direkt an den Thermostaten bedienen willst. Deine Zeitpläne und Zieleinstellungen bleiben dabei, wie sie sind.

Solange der Schalter `aus` ist, pausieren Fenster- und Anwesenheitssteuerung, Sync und Isolationsregeln, und ein Boost lässt sich nicht starten. Der Zeitplan und Befehle an die Gruppe aktualisieren weiter den Zielzustand, den die Geräte beim Einschalten bekommen. Nur das Ausschalten der Gruppe wirkt sofort.

Was bei ausgeschaltetem Schalter mit den Geräten passiert, legt die **Aktion des Hauptschalters** fest (Erweiterte Einstellungen):

*   **Ausschalten** (Standard): Alle Mitglieder werden ausgeschaltet und bleiben aus.
*   **Temperatur setzen:** Alle Mitglieder werden auf einen festen Sollwert (**Zieltemperatur des Hauptschalters**) gesetzt und dort gehalten, z. B. als Frostschutz. Geändert wird nur der Sollwert, nicht die Betriebsart: Ein ausgeschaltetes Gerät bleibt in der Regel aus, und ein kühlendes Gerät würde auf diesen Wert kühlen — die Option ist also für Heizgruppen gedacht. Geräte, die statt eines einzelnen Sollwerts nur einen Temperaturbereich unterstützen, werden nicht angesprochen.
*   **Geräte freigeben:** Gibt die Geräte für den Handbetrieb frei — die Gruppe sendet keine Befehle und greift nicht ein, sodass du sie direkt am Thermostat bedienst, als wären sie nicht gruppiert. Die Sensor-Kalibrierung läuft weiter, und ein explizites Ausschalten der Gruppe erreicht weiterhin alle Mitglieder.

Beim Umschalten:

*   **Schalter AUS:** Führt die gewählte Aktion aus, bricht einen aktiven Boost ab und hebt alle Geräte-Isolationen auf. Solange der Schalter aus ist, greifen keine Isolationsregeln. Die Gruppe bleibt blockiert, bis der Schalter wieder eingeschaltet wird.
*   **Schalter EIN:** Hebt die Sperre auf und stellt alle Mitglieder auf den aktuellen Zielzustand der Gruppe wieder her — einschließlich des Zeitblocks, der in diesem Moment aktiv ist. Danach werden die Isolationsregeln neu ausgewertet.
*   **Neustart:** Der Schalterzustand bleibt über einen Neustart von Home Assistant hinweg erhalten; der Zeitplan greift beim Hochfahren nicht ein.

### Gruppen-Offset

Eine dedizierte `number`-Entität erlaubt dir, eine globale Temperaturverschiebung (±5,0 °C) auf alle Gruppenmitglieder anzuwenden. Nutze sie, um das Komfortniveau des Raums vorübergehend anzupassen, ohne deinen zugrunde liegenden Zeitplan oder deine Zieleinstellungen zu ändern. Der Offset wirkt als nicht-destruktive Ebene: Ein Offset von +1,5 °C verschiebt einen morgendlichen Sollwert von 20 °C auf 21,5 °C und folgt automatisch einem Zeitplan-Übergang auf 23,5 °C am Abend.

*   **Automatisches Zurücksetzen:** Wird eine Temperatur direkt an der Gruppe gesetzt (über UI oder Dienst), wird der Offset automatisch auf `0` zurückgesetzt. Die Wahl eines Gruppen-Presets nicht: Wie bei einem Zeitblock wird dessen Temperatur um den Offset verschoben.
*   **Persistenz:** Der Offset-Wert übersteht Home-Assistant-Neustarts.

## Dashboard-Karte

Die Integration bringt eine eigene Dashboard-Karte mit. Füge sie wie jede andere
Karte hinzu — sie erscheint im Karten-Picker als **Climate Group Helper Card**,
und unter **Nach Entität** wird sie für jede Gruppe vorgeschlagen. Sie braucht
weder einen zusätzlichen Resource-Eintrag noch ein separates Repository.

Jeder Teil lässt sich im Karten-Editor ein- und ausblenden:

*   **Kopfzeile**
    *   **Name** — der Name der Gruppe oder ein eigener
    *   **Hauptschalter**
    *   **Verlauf**-, **Einstellungen**- und **Mehr-Infos**-Schaltfläche
*   **Bedienelemente**
    *   **Schieberegler** mit **−/+-Tasten** und einem **Ansichtsumschalter** zwischen Temperatur, Luftfeuchte und Gruppen-Offset
    *   **Funktionskacheln** — Modus, Preset, Lüfter und Schwenk
    *   **Boost-Schaltfläche** — startet einen Boost mit festgelegter Temperatur und Dauer; der nächste Tipp beendet ihn.
    *   **Reset-Schaltfläche** — setzt vorübergehende Änderungen zurück, etwa eine manuelle Änderung gegenüber dem Zeitplan, einen Boost oder den Offset.
*   **Statusbereich**
    *   **Panel** — was die Gruppe blockiert oder woher ihr Ziel kommt, der Zeitplan, die Mitglieder und die schwächste **Batterie**. Ein Tipp auf die Mitglieder-Punkte oder die Batterie zeigt die Liste der Geräte, mit der Batterie jedes Geräts. „Dienst“ markiert einen per Dienstaufruf gesetzten Zeitplan. Das **Abweichungs-Badge** öffnet die Abweichungen über der Karte.
    *   **Badges** — eins pro Funktion: leuchtet, solange sie eingreift, verblasst mit Pausenzeichen, solange ein Zeitblock oder ein Preset sie pausiert.
    *   **Abweichungen** — isolierte, außerhalb des Bereichs liegende oder nicht erreichbare Geräte, Sensoren, die die Gruppe nicht lesen kann, schwache Batterien und Einstellungen, bei denen die Geräte uneinig sind.
*   **Demo-Modus** — die Karte mit erfundenen Daten, ohne Gruppe.

**Entwickler-Anleitung**: Der Quellcode der Karte und eine [Anleitung für eigene Karten oder Änderungen an dieser](frontend/README.md) (englisch) liegen im Repository.

## Was die Gruppe über sich selbst berichtet

Über die üblichen Klimawerte hinaus veröffentlicht die Gruppe ihren eigenen Zustand als Attribute — was sie gerade beabsichtigt, warum sie handelt oder eben nicht, und wie ihre Geräte dastehen. Du findest sie im Dialog „Mehr Infos“ unter **Attribute**, kannst sie auf einem Dashboard anzeigen oder in einer Automatisierung abfragen.

Die meisten erklären sich selbst. Diese hier sind es wert, sie zu kennen, geordnet nach der Frage, die sie beantworten.

### Welche Geräte auseinanderlaufen

Zwei Heizkörper im Wohnzimmer, einer auf 21°, der andere auf 23°: Die Gruppe zeigt als Zieltemperatur den Durchschnitt, und dieser Zahl sieht man nicht an, dass die Geräte auseinandergelaufen sind. Genau das listet `member_divergence` auf — je Einstellung, welches Gerät auf welchem Wert steht:

```yaml
member_divergence:
  temperature:
    climate.wohnzimmer_links: 21.0
    climate.wohnzimmer_rechts: 23.0
```

Sind sich alle einig, ist es leer. Zwei Details machen es verlässlich:

*   **Isolierte und offline Geräte bleiben außen vor.** Ein isoliertes Gerät soll abweichen — würde es mitzählen, meldete die Gruppe eine Abweichung, solange die Isolation dauert.
*   **Mitglieder-Offsets werden berücksichtigt.** Sind Offsets konfiguriert, wird auf der logischen Einstellung verglichen, während die aufgeführten Werte die tatsächlichen der Geräte bleiben. Zwei Thermostate mit +1 und −1 gelten deshalb als einig — dieser Unterschied ist ja genau der gewünschte.

Dazu listet die Gruppe ihre Geräte auf:

*   **`member_entities`** — alle Mitgliedsgeräte, immer vorhanden. Mit **Mitgliederliste bereitstellen** erscheint dieselbe Liste zusätzlich als `entity_id`, damit der Dialog „Mehr Infos“ die Mitglieder anzeigt.
*   **`member_offsets`** — die konfigurierten Temperatur-Offsets je Gerät, nur die ungleich 0. Erklärt, warum ein Gerät auf einem anderen Sollwert läuft als die Gruppe. Fehlt, wenn es keine gibt.
*   **`current_hvac_modes`** — die Modi der Geräte, die die Gruppe gerade mitzählt, ohne isolierte und offline Geräte.

### Warum die Gruppe nicht das tut, was du erwartest

*   **`blocking_sources`** — vorhanden, sobald etwas die Gruppe zurückhält, samt Angabe wodurch: `window`, `presence`, `switch`. Solange dort etwas steht, gibt die Gruppe keine Änderungen an ihre Geräte weiter. Blockiert nichts, fehlt das Attribut.
*   **`blocking_reason`** — von allem, was dort steht, das, was gerade den Ausschlag gibt, und seit wann (`source` und `since`): Der Hauptschalter geht einem Fenster vor, ein Fenster der Anwesenheitssteuerung. Nach einem Neustart von Home Assistant zählt die Zeit ab dem Neustart. Blockiert nichts, fehlt das Attribut.
*   **`main_switch_entity_id`** — der Hauptschalter der Gruppe, damit ein Dashboard oder eine Automation ihn findet, ohne seinen Namen raten zu müssen.
*   **`main_switch_action`** — wie sich der Hauptschalter im ausgeschalteten Zustand verhält: `off`, `temperature` oder `release`. Wird zusammen mit `main_switch_entity_id` bereitgestellt.
*   **`isolated_members`** — Geräte, die eine Isolationsregel gerade ausschließt. Sie behalten ihren eigenen Zustand und bleiben aus den Werten der Gruppe heraus.
*   **`oob_members`** — Geräte, deren eigener Temperaturbereich das Gruppenziel nicht einschließt.
*   **`master_entity_id`** — welches Gerät gerade als Master-Gerät der Gruppe festgelegt ist. Nur vorhanden, wenn eines konfiguriert ist.
*   **`master_fallback_active`** — das konfigurierte Master-Gerät ist nicht verfügbar und die Gruppe rechnet ohne es.
*   **`unavailable_sensors`** — die Sensoren, die die Gruppe nicht lesen kann: fehlend, unbekannt oder nicht verfügbar. Sind alle lesbar, fehlt das Attribut.

### Was die Gruppe vorhat und woher es kam

*   **`target_state`** — die Einstellungen, die die Gruppe für ihre Geräte vorhält. Genau dorthin wird zurückgestellt, wenn ein Fenster schließt (mit **Gesamter Zielzustand**) oder eine Isolation endet; übersteht Neustarts.
*   **`last_source`, `last_entity`, `last_changed`** — was den Zielzustand zuletzt geändert hat: ein Zeitplan, ein direkter Befehl, ein Gerät unter Mirror-Sync — und wann.
*   **`last_active_hvac_mode`** — der letzte Modus außer `off`. Damit werden Geräte geweckt, wenn ein Boost auf einer ausgeschalteten Gruppe startet.
*   **`active_member_count` / `total_member_count`** — wie viele Geräte tatsächlich laufen, von wie vielen konfigurierten.
*   **`group_offset`** — der aktuelle **Gruppen-Offset**, immer vorhanden, auch bei 0. Die Geräte laufen auf dem Sollwert der Gruppe plus diesem Offset.
*   **`offset_entity_id`** — die Entität des Gruppen-Offset-Reglers, damit ein Dashboard sie findet. Vorhanden, wenn der Regler existiert.

### Was gerade in Kraft ist

*   **`enabled_features`** — welche Funktionen überhaupt konfiguriert sind (`window`, `presence`, `schedule`, `sync`, `isolation`, `range_template`, `calibration`, `master`), damit ein Dashboard „aus" von „nicht eingerichtet" unterscheiden kann.
*   **`effective_sync_mode` / `effective_sync_attributes`** — die Sync-Einstellungen, die *jetzt gerade* gelten, inklusive einer vorübergehenden Übersteuerung durch Zeitblock oder Preset — nicht zwingend das, was die Einstellungsseite zeigt.
*   **`config_overrides`** — die Meta-Keys, die ein Zeitblock oder Preset gerade anwendet.
*   **`active_schedule_entity` / `active_schedule_bypass_entity`** — der Zeitplan bzw. Kalender und der Bypass-Kalender, denen die Gruppe gerade folgt.
*   **`schedule_entity_overridden` / `schedule_bypass_entity_overridden`** — vorhanden, solange ein Dienstaufruf die konfigurierte Zeitplan- bzw. Bypass-Entität ersetzt hat.
*   **`active_schedule_layer`** — woher der aktuelle Zeitblock kommt: `main`, `bypass`, `fallback` oder `none`.
*   **`schedule_fallback_payload_active`** — der Fallback-Zustand gilt, weil der Zeitplan gerade keinen aktiven Zeitblock hat.
*   **`schedule_fallback_payload`** — der Fallback-Zustand, wenn er per Dienst gesetzt wurde. Fehlt, solange der aus den Gruppeneinstellungen gilt.
*   **`active_schedule_slot_title`** — der Titel des laufenden Kalendereintrags, wenn ein Kalender den Zeitplan steuert.
*   **`active_virtual_preset`** — das aktive Gruppen-Preset, falls eines gewählt ist.
*   **`runtime_group_presets`** — die per Dienst gesetzten Gruppen-Presets mit ihren Werten. Fehlt, wenn keine gesetzt sind.
*   **`boost_temperature` / `boost_until`** — Sollwert und Endzeit eines laufenden Boosts.
*   **`schedule_hold_until`** — wann eine manuelle Änderung aufhört zu halten und der Zeitplan wieder übernimmt. Fehlt, wenn nichts hält.
*   **`schedule_hold_duration`** — die manuelle Haltezeit in Minuten, wenn sie per Dienst gesetzt wurde. Fehlt, solange die Dauer aus den Gruppeneinstellungen gilt.

## Konfigurationsoptionen

Was jede Option macht und ihr Standardwert. Wie die Funktionen arbeiten, steht in den verlinkten Abschnitten.

### Mitglieder & Gruppenverhalten

| Option | Beschreibung |
|--------|-------------|
| **Klimageräte** | Die Mitglieder der Gruppe. |
| **Master-Gerät** | *(Optional)* Das Mitglied, das die Gruppe anführt. Siehe [Master-Gerät](#master-gerät). |
| **HVAC-Modus-Strategie** | Welchen Modus die Gruppe zeigt, wenn ihre Geräte sich unterscheiden, siehe unten. |
| **Funktionsstrategie** | Welche Funktionen die Gruppe anbietet, siehe unten. |
| **Außerhalb-Bereich-Aktion** | *(Nur Union)* Was passiert, wenn eine Zieltemperatur außerhalb des Bereichs eines Geräts liegt, siehe unten. |
| **Aktion bei nicht unterstütztem HVAC-Modus** | *(Nur Union)* Was mit Geräten passiert, die den gewählten Modus nicht unterstützen, siehe unten. |

### HVAC-Modus-Strategie

| Strategie | Verhalten |
|----------|----------|
| **Normal (Standard)** | Die Gruppe zeigt den häufigsten Modus und `aus` nur, wenn alle Geräte aus sind. |
| **Aus-Priorität** | Die Gruppe zeigt `aus`, sobald *irgendein* Gerät aus ist. |
| **Auto** | Die Gruppe zeigt einen neuen Modus erst, wenn alle Geräte gefolgt sind: `aus`, wenn alle aus sind, jeden anderen Modus, wenn keines mehr aus ist. Nützlich für Automationen, die warten, bis ein Befehl bei jedem Gerät angekommen ist. |

### Funktionsstrategie

| Strategie | Verhalten |
|----------|----------|
| **Schnittmenge (Standard)** | Die Gruppe bietet nur an, was *alle* Geräte unterstützen, etwa Lüfterstufen. Ihr Temperaturbereich ist der, den alle Geräte gemeinsam haben. |
| **Union** | Die Gruppe bietet alles an, was *irgendein* Gerät unterstützt. Ihr Temperaturbereich reicht vom niedrigsten bis zum höchsten Wert aller Geräte. |

### Außerhalb-Bereich-Aktion *(nur Union)*

| Aktion | Verhalten |
|--------|-------------|
| **Ausschalten (Standard)** | Das Gerät wird ausgeschaltet und wieder eingeschaltet, sobald das Ziel in seinem Bereich liegt. |
| **Auf Grenzwert begrenzen** | Das Gerät wird auf die nächstgelegene Temperatur gesetzt, die es unterstützt. |

### Aktion bei nicht unterstütztem HVAC-Modus *(nur Union)*

| Aktion | Verhalten |
|--------|-------------|
| **Ignorieren (Standard)** | Das Gerät bleibt in seinem aktuellen Modus. Ausnahme: Steht die Gruppe auf Auto, laufen Heizkörper ohne eigenes Auto in Heat und folgen der Gruppentemperatur. |
| **Ausschalten** | Das Gerät wird ausgeschaltet, etwa eine Klimaanlage, während die Gruppe heizt. |

### Temperatur- & Feuchtigkeitseinstellungen

So funktioniert es: [Externe Sensoren](#externe-sensoren) und [Geräte-Kalibrierung](#geräte-kalibrierung).

| Option | Beschreibung |
|--------|-------------|
| **Zieltemperatur** / **Aktuelle Temperatur** (und entsprechend für die Luftfeuchtigkeit) | Wie die Werte der Geräte zusammengefasst werden: **Mittelwert** (Standard), **Median**, **Minimum** oder **Maximum**. |
| **Zieltemperatur Präzision** / **Ziel-Feuchtigkeit Präzision** | Rundet den Zielwert, den die Gruppe anzeigt, auf halbe oder ganze Zahlen. Die an die Geräte gesendeten Werte bleiben, wie sie sind. Standard: keine Rundung. |
| **Master-Zieltemperatur verwenden** / **Master-Zielfeuchtigkeit verwenden** | *(Erfordert Master-Gerät)* Die Gruppe zeigt den Zielwert des Masters statt des zusammengefassten, solange der Master verfügbar ist. Das betrifft nur die Anzeige. |
| **Min. Temp bei 'Aus'** | Schaltet die Gruppe ein Gerät aus, stellt sie es zusätzlich auf seine eigene Minimaltemperatur. Für TRVs, die ihr Ventil im Aus nicht ganz schließen. Für Geräte ohne Aus-Modus siehe [Aus-Vorlage](#aus-vorlage). |
| **Externe Temperatursensoren** / **Externe Feuchtigkeitssensoren** | Ein oder mehrere Sensoren, deren Messwerte die Gruppe statt der Werte ihrer Mitglieder verwendet. |
| **Schreibe externe Temp. in Entitäten** / **Schreibe externe Feuchtigkeit in Entitäten** | Die Number-Entitäten der Geräte, die den Sensorwert bekommen. |
| **Kalibrierungs-Modus** | **Absolut** (Standard), **Offset** oder **Skaliert**. |
| **Invertierte Offset-Ziele** | *(Nur im Offset-Modus)* Geräte, die bei einem höheren Offset eine niedrigere Temperatur melden. Speichere die Geräte zuerst unter **Schreibe externe Temp. in Entitäten**, dann erscheinen sie in dieser Liste. |
| **Kalibrierungs-Heartbeat** | Sendet den Kalibrierungswert im angegebenen Minutenabstand erneut. Standard: 0 (aus). |
| **Ausgeschaltete Mitglieder ignorieren** | Sendet keine Kalibrierungswerte an ausgeschaltete Geräte. Das schont den Akku. |
| **Ausgeschaltete Mitglieder von Temperatur ausschließen** | Lässt ausgeschaltete Geräte bei der aktuellen und der Zieltemperatur weg, damit ein kalter Heizkörper den Durchschnitt nicht nach unten zieht. |

### Sync-Modus

So funktioniert es: [Sync-Modi](#erweiterte-sync-modi).

| Option | Beschreibung |
|--------|-------------|
| **Sync-Modus** | Was passiert, wenn ein Gerät direkt geändert wird: **Deaktiviert** (Standard), **Mirror**, **Lock**, **Mirror/Lock**, **Master/Lock** *(erfordert Master-Gerät)* oder **Nur übernehmen**. |
| **Sync-Attribute** | Die Attribute, nach denen der Modus unterscheidet, etwa HVAC-Modus oder Temperatur. Standard: alle. |
| **Aus-Status der Mitglieder respektieren (Sync)** | Der Sync-Modus lässt ausgeschaltete Geräte in Ruhe. Siehe [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren). |

### Fenstersteuerung

So funktioniert es: [Fenstersteuerung](#fenstersteuerung).

| Option | Beschreibung |
|--------|-------------|
| **Fenstersteuerungs-Modus** | **Deaktiviert** (Standard) oder **Aktiviert**. |
| **Manuelle Änderungen übernehmen** | Übernimmt Änderungen direkt an einem Gerät, solange Fenster offen sind. Standardmäßig deaktiviert. |
| **Aktion bei offenem Fenster** | **Ausschalten** (Standard) oder **Temperatur setzen**. |
| **Zieltemperatur bei offenem Fenster** | Die Temperatur für **Temperatur setzen**. |
| **Wiederherstellung beim Fensterschließen** | Was das Schließen des Fensters sendet: **Gesamter Zielzustand** (Standard) oder **Nur die geänderte Einstellung**. |
| **Raum-Fenstersensor** | *(Optional)* Der Sensor für eine schnelle Reaktion: ein Binärsensor, ein `input_boolean` oder ein Cover. Ein Cover gilt als offen, solange es nicht ganz geschlossen ist. Ist ein Sensor nicht verfügbar, gilt sein letzter bekannter Zustand. |
| **Zonen-Fenstersensor** | *(Optional)* Der Sensor für eine langsame Reaktion, etwa für die ganze Etage. Er muss den Raumsensor enthalten, wenn beide genutzt werden. |
| **Verzögerung Raum** / **Verzögerung Zone** | Wie lange ein Fenster offen sein muss, bevor die Gruppe reagiert. Standard: 15 Sekunden / 5 Minuten. |
| **Verzögerung Schließen** | Wie lange die Fenster geschlossen sein müssen, bevor die Gruppe die Geräte wiederherstellt. Standard: 30 Sekunden. |

### Anwesenheitssteuerung

So funktioniert es: [Anwesenheitssteuerung](#anwesenheitssteuerung).

| Option | Beschreibung |
|--------|-------------|
| **Präsenzmodus** | **Deaktiviert** (Standard) oder **Aktiviert**. |
| **Präsenz-Trigger** | Eine oder mehrere Entitäten, die Anwesenheit melden. `off`, `not_home` und `away` gelten als abwesend, alles andere als anwesend, auch ein nicht verfügbarer Sensor. |
| **Anwesenheitszone** | *(Optional)* Eine Person oder ein Device Tracker gilt nur in einer dieser Zonen als anwesend. |
| **Abwesenheits-Aktion** | **Ausschalten** (Standard), **Abwesenheits-Versatz**, **Abwesenheits-Temperatur (fest)**, **Abwesenheits-Temperatur (Grenze)** oder **Abwesenheits-Preset**. |
| **Abwesenheits-Temperaturversatz** | Der Versatz für **Abwesenheits-Versatz**, z. B. `−2,0 °C`. |
| **Abwesenheits-Temperatur** | Die Temperatur oder die Grenze für die beiden Aktionen **Abwesenheits-Temperatur**. |
| **Abwesenheits-Preset** | Das Preset für **Abwesenheits-Preset**. |
| **Abwesenheits-Verzögerung** / **Rückkehr-Verzögerung** | Wie lange alle weg oder jemand zurück sein muss, bevor die Gruppe reagiert. Standard: 0 Sekunden. |
| **Aus-Status der Mitglieder respektieren (Anwesenheit)** | Lässt ausgeschaltete Geräte in Ruhe: **Deaktiviert** (Standard), **Beim Verlassen**, **Bei der Rückkehr** oder **Beim Verlassen und bei der Rückkehr**. Siehe [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren). |

### Zeitplan-Automatisierung

So funktioniert es: [Zeitplan-Automatisierung](#zeitplan-automatisierung).

| Option | Beschreibung |
|--------|-------------|
| **Haupt-Zeitplan / Kalenderentität** | Die `schedule.*`- oder `calendar.*`-Entität, die die Gruppe steuert. |
| **Fallback-Zustand bei inaktivem Haupt-Zeitplan / Kalender (YAML)** | *(Optional)* Was außerhalb der aktiven Zeitblöcke gilt, siehe [Fallback bei inaktivem Zeitplan](#fallback-bei-inaktivem-zeitplan). |
| **Bypass-Zeitplan / Kalenderentität** | *(Optional)* Ein zweiter Zeitplan oder Kalender, der den Haupt-Zeitplan überschreibt, solange einer seiner Zeitblöcke aktiv ist. |
| **Per Dienst geänderte Werte beibehalten (Zeitplan)** | Behält per Dienst gesetzte Werte über einen Neustart hinweg. Siehe [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte). |
| **Aus-Status der Mitglieder respektieren (Zeitplan)** | Der Zeitplan lässt ausgeschaltete Geräte in Ruhe. Siehe [Aus-Status der Mitglieder respektieren](#aus-status-der-mitglieder-respektieren). |
| **Manuelle Haltezeit** | Wie lange eine manuelle Änderung an der Gruppe hält, bevor der Zeitplan wieder übernimmt. Standard: 0 (bis zum nächsten Zeitblock). |

### Gruppen-Presets

So funktioniert es: [Gruppen-Presets](#gruppen-presets).

| Option | Beschreibung |
|--------|-------------|
| **Gruppen-Presets (YAML)** | Deine Presets, jeder Name mit den Werten, die er setzt. |
| **Per Dienst geänderte Werte beibehalten (Presets)** | Behält per Dienst gesetzte Presets über einen Neustart hinweg. Siehe [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte). |

### Mitglieder-Offsets

So funktioniert es: [Mitglieder-Offsets](#mitglieder-offsets).

| Option | Beschreibung |
|--------|-------------|
| **Geräte-Offsets** (ein Feld pro Mitglied) | Wie viel wärmer oder kühler dieses Gerät läuft als das Ziel der Gruppe, bis ±20 °C in Schritten von 0,5 °C. |
| **Mitglieds-Offset korrigieren** | Die Gruppe zeigt ihre Temperatur ohne die Offsets. Standardmäßig aktiviert. |

### Mitglieder-Isolation

So funktioniert es: [Mitglieder-Isolation](#mitglieder-isolation).

| Option | Beschreibung |
|--------|-------------|
| **Anzahl der Regeln** | 1 bis 4 Regeln. Speichere nach einer Änderung, um die Abschnitte der Regeln ein- oder auszublenden. |
| **Zu isolierende Entitäten** | Die Mitglieder, die diese Regel isoliert. Bei **Mitglied aus** heißt leer: alle Mitglieder. |
| **Trigger-Typ** | **Deaktiviert** (Standard), **Binärer Sensor**, **HVAC-Modus** oder **Mitglied aus**. |
| **Isolationssensor** | Der Sensor für **Binärer Sensor**. |
| **HVAC-Modus-Trigger** | Die Gruppenmodi für **HVAC-Modus**. |
| **Aktivierungsverzögerung** / **Wiederherstellungsverzögerung** | Wie lange der Auslöser aktiv oder vorbei sein muss, bevor die Regel reagiert. Standard: 0 Sekunden. |
| **Isolationsaktion** | Was das Gerät bekommt, wenn es isoliert wird: **HVAC-Modus setzen** (Standard) oder **Preset-Modus setzen**. |
| **HVAC-Modus** | Der Modus für **HVAC-Modus setzen**. Standard: `off`. |
| **Preset-Modus** | Das Preset für **Preset-Modus setzen**. Ein Gerät, das es nicht unterstützt, wird stattdessen ausgeschaltet. |

### Mitglieder-Vorlage

So funktioniert es: [Bereichsvorlage](#bereichsvorlage) und [Aus-Vorlage](#aus-vorlage).

| Option | Beschreibung |
|--------|-------------|
| **Bereichsvorlage aktivieren** | Die Gruppe bietet Heizen/Kühlen für Geräte an, die nur eine einzige Zieltemperatur kennen. |
| **Deadband-Aktion** | Was ein Gerät bekommt, solange seine Temperatur zwischen den beiden Zieltemperaturen liegt: **Keine** (Standard), **Ausschalten** oder **Nur Lüftung**. |
| **Geräte, die heizen dürfen** / **Geräte, die kühlen dürfen** | *(Optional)* Beschränkt die gewählten Geräte auf das Heizen bzw. Kühlen; Geräte in beiden oder in keiner Liste machen, was sie können. |
| **Bedingtes Heizen/Kühlen** | Die Gruppe bietet Heizen/Kühlen nur an, solange mindestens ein erreichbares Mitglied heizen und eines kühlen kann. |
| **Im Totband entfeuchten** | Senkt die Luftfeuchtigkeit, solange die Temperatur im Totband liegt. |
| **Feuchtigkeits-Aktion** | Wie die Geräte entfeuchten: **Trocknen** (Standard) oder **Nur Lüftung**. |
| **Feuchtigkeits-Hysterese** | Wie breit der Bereich um die Zielfeuchtigkeit ist, in dem nicht umgeschaltet wird. Standard: 3 %. |
| **Deaktivierungsverzögerung** | Wie lange die Feuchtigkeits-Aktion weiterläuft, nachdem die Luftfeuchtigkeit weit genug gesunken ist. Standard: 0 Sekunden. |
| **Aus-Vorlage aktivieren** | Heizgeräte ohne Aus-Modus werden statt ausgeschaltet auf ihre Minimaltemperatur gestellt. |

### Erweiterte Einstellungen

| Option | Beschreibung |
|--------|-------------|
| **Aktion des Hauptschalters** | Was die Geräte bekommen, solange der Hauptschalter aus ist: **Ausschalten** (Standard), **Temperatur setzen** oder **Geräte freigeben**. Siehe [Hauptschalter](#hauptschalter). |
| **Zieltemperatur des Hauptschalters** | Die Temperatur für **Temperatur setzen**, z. B. 6 °C als Frostschutz. |
| **Entprellverzögerung** | Eine kurze Wartezeit vor dem Senden, damit beim Verschieben eines Reglers nicht jeder Zwischenwert gesendet wird. Standard: 0,3 Sekunden. |
| **Wiederholungsversuche** | Wie oft ein fehlgeschlagener Befehl erneut gesendet wird. Standard: 0 (aus). |
| **Wiederholungsverzögerung** | Die Zeit zwischen zwei Versuchen. Standard: 2,5 Sekunden. |
| **Wiederholung erzwingen** | Sendet Befehle immer an alle Mitglieder, auch wenn sie den Zielzustand schon melden. Für Geräte, die ihren Zustand nicht zuverlässig melden, etwa per Infrarot gesteuerte Klimaanlagen. |
| **Verzögerung zwischen Mitglieder-Befehlen** | Eine Pause zwischen den Befehlen an die einzelnen Mitglieder. Hilft, wenn es dein Netzwerk oder deine Bridge überlastet, alle Geräte auf einmal anzusteuern, etwa bei IR-Blastern und manchen Zigbee-Koordinatoren. Standard: 0 Sekunden (aus). |
| **Optimistische UI-Übergangszeit** | Wie lange die Gruppe den von dir gesetzten Wert zeigt, solange langsame Geräte ihn noch nicht bestätigt haben. Standard: 3 Sekunden. |
| **Smarte Sensoren bereitstellen** | Erstellt einen Temperatur- und einen Feuchtigkeitssensor mit den Werten der Gruppe, etwa für Verlaufsgraphen. |
| **Mitgliederliste bereitstellen** | Fügt die Mitgliederliste als `entity_id` hinzu, damit Home Assistants Dialog „Mehr Infos“ die Mitglieder zeigt und Templates `expand()` nutzen können. |
| **Konfigurations-Sensor bereitstellen** | Erstellt einen Diagnose-Sensor mit den Einstellungen der Gruppe, siehe [Sicherung & Migration](#sicherung--migration). |

Der Schalter **Alle Sektionen standardmäßig aufklappen** öffnet alle Abschnitte des Optionsdialogs gleich beim Aufruf.

---

## Dienste

Zusätzlich zu den Standard-Klima-Diensten von Home Assistant bietet die Integration folgende Dienste. Alle außer `climate_group_helper.apply_config` setzen voraus, dass **Erweiterte Funktionen** für die Zielgruppe aktiviert sind.

### Per Dienst gesetzte Werte

Haupt-Zeitplan, Bypass-Zeitplan, Fallback-Zustand, manuelle Haltezeit und Gruppen-Presets lassen sich in den Einstellungen der Gruppe oder per Dienst setzen. Für alle gelten dieselben Regeln:

*   **Der per Dienst gesetzte Wert hat Vorrang.** Die Einstellungen bleiben unverändert, und die Einstellungsseite zeigt weiterhin deren Werte. Was per Dienst gesetzt ist, steht in den [Attributen der Gruppe](#was-gerade-in-kraft-ist).
*   **Ein Aufruf des Dienstes ohne Wert** entfernt den per Dienst gesetzten Wert, und der aus den Einstellungen gilt wieder. Dasselbe macht der [Reset-Dienst](#climate_group_helperreset).
*   **Ein Neustart oder das Speichern der Gruppeneinstellungen** verwirft den Wert, außer **Per Dienst geänderte Werte beibehalten** ist aktiviert (je eine Option für Zeitplan und Presets).

Bei Gruppen-Presets gilt das pro Preset: Die Gruppe bietet die Presets aus den Einstellungen und die per Dienst gesetzten kombiniert an. Bei gleichem Namen gilt das per Dienst gesetzte. Ein Aufruf ohne Presets entfernt alle per Dienst gesetzten.

### `climate_group_helper.boost`

Setzt die Gruppe vorübergehend für eine feste Dauer auf eine Zieltemperatur. Läuft der Timer ab, stellt sich die Gruppe automatisch auf den aktiven Zeitplan-Zeitblock (falls konfiguriert) oder ihren vorherigen Zielzustand zurück.

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `hvac_mode` | Nein | Der Modus, in dem der Boost läuft: `heat`, `cool`, `dry` oder `fan_only`. Ohne Angabe läuft er im aktuellen Modus der Gruppe oder, wenn sie aus ist, in ihrem letzten aktiven Modus. Heizen/Kühlen und Auto haben keine einzelne Zieltemperatur; dort läuft der Boost in `heat`. |
| `temperature` | Nein* | Absolute Zieltemperatur während des Boosts (z. B. `24.0`). |
| `temperature_offset` | Nein* | Relativer Offset, der zur aktuellen Zieltemperatur addiert wird (z. B. `+3.0` oder `−2.0`). |
| `duration` | **Ja** | Dauer in Minuten (Minimum 1). |

*\*Gib entweder `temperature` oder `temperature_offset` an. Der Offset funktioniert nur im eigenen Modus der Gruppe und nicht bei Heizen/Kühlen oder Auto; verwende dort `temperature`.*

**Während der Boost läuft**

*   **Zeitplan und Bypass laufen im Hintergrund weiter.** Was sie setzen, gilt, sobald der Boost endet. Selbst wenn ein Zeitblock die Gruppe ausschaltet, laufen die Geräte bis dahin weiter.
*   **Änderungen direkt an einem Gerät** werden nicht übernommen. Endet der Boost, bekommt das Gerät wieder das Ziel der Gruppe.

**Was den Boost vorzeitig beendet**

*   **Ein Befehl an die Gruppe**, etwa eine neue Temperatur.
*   **Eine Sperre:** Ein Fenster wird geöffnet, die letzte Person geht oder der Hauptschalter wird ausgeschaltet. Während einer Sperre lässt sich auch kein Boost starten.
*   **Ein Gerät ausschalten**, wenn der Sync-Modus daraufhin die ganze Gruppe ausschaltet: bei Mirror und Mirror/Lock jedes Gerät, bei Master/Lock nur der Master. Mit **Aus-Status der Mitglieder respektieren (Sync)** muss es außerdem das letzte noch laufende Gerät sein; das gilt dann auch bei Lock. In allen anderen Fällen läuft der Boost weiter.

**Welche Geräte mitmachen**

Mit der Funktionsstrategie **Union** machen nur Geräte mit, die den Modus des Boosts anbieten; mit **Schnittmenge** wird er wie jeder andere Gruppenbefehl gesendet. Kann kein Gerät den Boost ausführen, meldet der Dienst einen Fehler, und nichts ändert sich.

**Beispiel (absolut):**
```yaml
service: climate_group_helper.boost
target:
  entity_id: climate.my_group
data:
  temperature: 24.0
  duration: 30
```

**Beispiel (Offset):**
```yaml
service: climate_group_helper.boost
target:
  entity_id: climate.my_group
data:
  temperature_offset: 3.0
  duration: 30
```

### `climate_group_helper.set_schedule_entity`

Stellt die Gruppe auf einen anderen Zeitplan oder Kalender um. Wie sich das zu den Gruppeneinstellungen verhält, steht unter [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `schedule_entity` | Nein | Die Entitäts-ID des neuen Zeitplans oder Kalenders (z. B. `schedule.*` oder `calendar.*`). Wenn weggelassen, kehrt die Gruppe zu ihrer konfigurierten Standard-Zeitplan-Entität zurück. |

Jeder Aufruf wendet den aktuellen Zeitblock sofort an, auch einer ohne Entität — außer es läuft eine [manuelle Haltezeit](#zeitplan-automatisierung), dann wartet der Zeitblock deren Ende ab. Der aktive Zeitplan steht im Statusbereich der Dashboard-Karte.

**Beispiel:**
```yaml
service: climate_group_helper.set_schedule_entity
target:
  entity_id: climate.my_group
data:
  schedule_entity: schedule.guest_mode
```

### `climate_group_helper.reset`

Entfernt per Dienst gesetzte Werte und vorübergehende Änderungen wie einen Boost oder den Gruppen-Offset. Nützlich, um temporäre Automatisierungszustände zu beenden oder eine Gruppe auf ihren Standard zurückzubringen.

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `everything` | Nein | Setzt alle folgenden Bereiche auf einmal zurück. Die einzelnen Felder werden dann ignoriert. |
| `boost` | Nein | Bricht einen aktiven Boost ab und stellt den Zielzustand wieder her. |
| `offset` | Nein | Setzt den globalen Temperatur-Offset der Gruppe auf 0.0 zurück. |
| `schedule` | Nein | Setzt die aktive Zeitplan-Entität und die manuelle Haltezeit auf ihre konfigurierten Standardwerte zurück und beendet eine manuelle Haltezeit, sodass der aktuelle Zeitblock sofort gilt. |
| `bypass` | Nein | Setzt die aktive Bypass-Entität auf den konfigurierten Standard zurück und nimmt Bypass-Anpassungen zurück. |
| `fallback` | Nein | Setzt den Fallback-Zustand auf den konfigurierten Standard zurück. |
| `presets` | Nein | Entfernt alle per Dienst gesetzten Presets. Die Presets aus den Einstellungen bleiben unverändert. |

Setze mindestens einen Bereich auf `true` oder nutze `everything: true`, um alles zurückzusetzen. Ein Aufruf ohne jede Auswahl wird abgelehnt.

**Beispiel — Alles zurücksetzen:**
```yaml
service: climate_group_helper.reset
target:
  entity_id: climate.my_group
data:
  everything: true
```

**Beispiel — Nur Boost und Offset zurücksetzen:**
```yaml
service: climate_group_helper.reset
target:
  entity_id: climate.my_group
data:
  boost: true
  offset: true
```

### `climate_group_helper.set_schedule_bypass_entity`

Stellt die Gruppe auf einen anderen Bypass-Zeitplan oder -Kalender um. Wie sich das zu den Gruppeneinstellungen verhält, steht unter [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).

Der Bypass-Zeitplan fungiert als Prioritätsebene, die den Haupt-Zeitplan überschreibt. Während ein Bypass aktiv ist, verfolgt die Gruppe den Haupt-Zeitplan weiterhin im Hintergrund; endet der Bypass, wird der aktuell gültige Haupt-Zustand wiederhergestellt (Attribute, die nur der Bypass geändert hat, fallen auf ihre Werte vor dem Bypass zurück).

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `schedule_bypass_entity` | Nein | Die Entitäts-ID des neuen Bypass-Zeitplans oder -Kalenders (z. B. `schedule.*` oder `calendar.*`). Wenn weggelassen, kehrt die Gruppe zu ihrer konfigurierten Standard-Bypass-Zeitplan-Entität zurück. |

**Beispiel:**
```yaml
service: climate_group_helper.set_schedule_bypass_entity
target:
  entity_id: climate.my_group
data:
  schedule_bypass_entity: calendar.holiday_schedule
```

Jeder Aufruf wendet den aktuellen Zeitblock sofort an, außer es läuft eine manuelle Haltezeit; ein bereits aktiver Bypass-Zeitblock beendet sie. Ohne Entität und ohne Bypass-Zeitplan in den Einstellungen läuft die Gruppe ohne Bypass.

### `climate_group_helper.set_schedule_fallback_payload`

Setzt den [Fallback-Zustand](#fallback-bei-inaktivem-zeitplan), der gilt, wenn der Zeitplan inaktiv ist, zum Beispiel für saisonale Sollwert-Änderungen. Ist der Zeitplan gerade inaktiv, gilt der neue Zustand sofort, außer es läuft eine manuelle Haltezeit. Wie sich das zu den Gruppeneinstellungen verhält, steht unter [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `fallback_payload` | Nein | Der neue Fallback-Zustand im gleichen YAML-Format wie die Einstellung „Fallback bei inaktivem Zeitplan" (z. B. `temperature: 17.0`, `hvac_mode: heat`). Wenn weggelassen oder leer, kehrt die Gruppe zu ihrem konfigurierten Fallback-Zustand zurück. |

**Beispiel:**
```yaml
service: climate_group_helper.set_schedule_fallback_payload
target:
  entity_id: climate.my_group
data:
  fallback_payload: |
    temperature: 19.0
    hvac_mode: heat
```

### `climate_group_helper.set_schedule_hold_duration`

Ändert die Dauer der **Manuellen Haltezeit**. Wie sich das zu den Gruppeneinstellungen verhält, steht unter [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `duration` | Nein | Haltezeit in Minuten, `0` bis `480`. `0` schaltet die Haltezeit aus, auch wenn in den Gruppeneinstellungen eine Dauer steht. Wenn weggelassen, kehrt die Gruppe zur Dauer aus ihren Einstellungen zurück. |

Eine laufende Haltezeit behält ihr Ende: Eine neue Dauer gilt ab der nächsten manuellen Änderung. Nur `0` beendet eine laufende Haltezeit sofort, und der aktuelle Zeitblock übernimmt.

**Beispiel:**
```yaml
service: climate_group_helper.set_schedule_hold_duration
target:
  entity_id: climate.my_group
data:
  duration: 120
```

### `climate_group_helper.set_group_preset`

Erstellt, ändert oder entfernt [Gruppen-Presets](#gruppen-presets). Ein Aufruf ändert nur die Presets, die er nennt; alle anderen bleiben, wie sie sind. Wie sich das zu den Gruppeneinstellungen verhält, steht unter [Per Dienst gesetzte Werte](#per-dienst-gesetzte-werte).

Änderst du genau das Preset, das gerade auf der Gruppe ausgewählt ist, werden dessen neue Werte sofort angewendet. Bei jedem anderen Preset ändert sich nur seine Definition.

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `payload` | Nein | Die zu setzenden Presets im selben YAML-Format wie in den Gruppeneinstellungen (z. B. `guest:` mit `temperature: 21.5`). Ein leeres Preset oder `null` entfernt dieses eine Preset, ein weggelassener oder leerer `payload` entfernt alle per Dienst gesetzten Presets. Presets aus den Einstellungen werden nie entfernt. |

**Beispiel — Presets hinzufügen oder aktualisieren:**
```yaml
service: climate_group_helper.set_group_preset
target:
  entity_id: climate.my_group
data:
  payload: |
    evening:
      temperature: 22.0
      hvac_mode: heat
    guest:
      temperature: 21.5
```

**Beispiel — Einzelnes Preset entfernen:**
```yaml
service: climate_group_helper.set_group_preset
target:
  entity_id: climate.my_group
data:
  payload:
    guest: null
```

### `climate_group_helper.apply_config`

Wendet eine portable JSON-Konfiguration auf eine Gruppe an. Nützlich, um Logikeinstellungen zwischen Gruppen zu kopieren oder eine Sicherung von einem Konfigurationssensor wiederherzustellen.

**Öffne danach die Einstellungen der Gruppe und speichere einmal.** Der Dienst prüft nur einzelne Werte; ob die Kombination sinnvoll ist, prüft erst der Einstellungsdialog und weist auf alles hin, was noch korrigiert werden muss.

Ein Wert, mit dem die Gruppe nichts anfangen kann, etwa aus einer älteren Version, wird übersprungen: Die Einstellung behält ihren bisherigen Wert, alles andere wird übernommen, und eine Fehlermeldung nennt, was übersprungen wurde.

**Dienst-Felder:**

| Feld | Erforderlich | Beschreibung |
|-------|----------|-------------|
| `settings` | **Ja** | Ein JSON-Objekt mit der Konfiguration. Quelle: Attribut `settings_json` eines Konfigurationssensors. |
| `include_member_list` | Nein | Wenn `true`, überschreibt die Mitgliederliste, das Master-Gerät, die Heiz-/Kühl-Rollenzuweisung pro Gerät und die Mitgliederlisten der Isolationsregeln. Standard: `false`. |
| `include_entity_selectors` | Nein | Wenn `true`, überschreibt verknüpfte Sensoren, die Kalibrierungs-Ziele, Offsets pro Mitglied und die Isolationssensoren. Standard: `false`. |

Standardmäßig werden nur Logikeinstellungen übertragen (Sync-Modi, Fenstersteuerung, Zeitpläne usw.). Setze die beiden Einschluss-Flags auf `true`, wenn du auch die Mitgliederliste, deren verknüpfte Sensoren und die Isolationsregeln (einschließlich ihrer Mitgliederlisten und Sensoren) kopieren möchtest. Der Gruppenname bleibt immer erhalten.

> [!IMPORTANT]
> **Neuladeverhalten:** Der Aufruf dieses Dienstes löst ein vollständiges Neuladen der Gruppen-Entität aus. Alle aktiven, nicht persistierten Timer (z. B. Boost, Fenster-Verzögerungen) werden sofort zurückgesetzt. Dies ist dasselbe Verhalten wie bei Änderungen über die UI.

## Sicherung & Migration

Die Integration bietet eingebaute Möglichkeiten, deine Logikeinstellungen zu sichern, wiederherzustellen und zu klonen.

*   **Konfigurations-Sensor:** Aktiviere **Konfigurations-Sensor bereitstellen** (Erweiterte Einstellungen), um eine diagnostische `sensor`-Entität zu erstellen. Ihr Attribut `settings_json` enthält einen portablen Schnappschuss aller Logikeinstellungen.
*   **Diagnose-Download:** Klicke direkt im Panel **Geräteinfo** (oder über das ⋮-Menü der Integration) auf **Diagnose herunterladen**.

**Beispiel — Einstellungen von einer Gruppe in eine andere kopieren:**
1. Aktiviere den Konfigurationssensor an der **Quell**-Gruppe.
2. Rufe den Dienst `apply_config` an der **Ziel**-Gruppe auf:

```yaml
service: climate_group_helper.apply_config
target:
  entity_id: climate.bedroom_group
data:
  settings: "{{ state_attr('sensor.living_room_group_configuration', 'settings_json') }}"
  include_member_list: false
  include_entity_selectors: false
```

3. Öffne die Einstellungen der **Ziel**-Gruppe und speichere einmal.

## Fehlerbehebung

### Probleme nach einem Update?
Falls du nach einem Update seltsames Verhalten bemerkst (z. B. Einstellungen werden nicht gespeichert), versuche zuerst, Home Assistant neu zu starten. Hilft das nicht, löst ein Neuerstellen der Gruppe in der Regel verbleibende migrationsbedingte Probleme. Sichere vorher ihre Einstellungen, siehe [Sicherung & Migration](#sicherung--migration).

### Debug-Protokollierung

#### Option 1: Über die UI (für Probleme, die du nachstellen kannst)
1. Gehe zu **Einstellungen** > **Geräte & Dienste** > **Geräte**.
2. Suche nach deiner **Climate Group** und klicke darauf.
3. Klicke im Panel **Geräteinfo** auf den Link **Climate Group Helper** (neben dem Symbol).
4. Klicke auf der Integrationsseite auf das **⋮-Menü** (oben rechts) und wähle **Debug-Protokollierung aktivieren**.
5. Reproduziere das Problem und deaktiviere dann die Protokollierung. Die Datei wird automatisch heruntergeladen.
   *(Hinweis: Bei startbedingten Problemen HA nach dem Aktivieren der Protokollierung neu starten.)*

#### Option 2: Über YAML (für sporadische Probleme)
Füge dies zu deiner `configuration.yaml` hinzu (erfordert Neustart):

```yaml
logger:
  default: info
  logs:
    custom_components.climate_group_helper: debug
```

Die Debug-Protokollierung bleibt dann dauerhaft aktiv, auch über Neustarts hinweg — tritt ein Problem auf, das du nicht gezielt auslösen kannst, enthält das Log die Details also bereits. Entferne den Eintrag wieder, wenn du fertig bist, da das Log deutlich wächst.

#### Log finden und teilen
Gehe zu **Einstellungen** > **System** > **Protokolle**. Die Seite zeigt standardmäßig eine verdichtete Liste der Fehler und Warnungen — Debug-Einträge erscheinen erst in der Rohansicht, die du über das **⋮-Menü** öffnest (englisch *Show raw logs*). Über die Download-Schaltfläche daneben speicherst du das Log als Datei.

Idealerweise teilst du die vollständige Log-Datei. Möchtest du keine unbeteiligten Daten teilen, kannst du sie auf nur die Einträge der Integration reduzieren:

```bash
grep 'climate_group_helper' home-assistant_*.log > cgh.log
```

## Mitwirken

Einen Fehler gefunden oder eine Idee? [Erstelle ein Issue](https://github.com/bjrnptrsn/climate_group_helper/issues) auf GitHub.

## Lizenz

MIT-Lizenz
