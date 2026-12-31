# 📅 Calendar Notify

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![version](https://img.shields.io/badge/version-v3.0.1-blue.svg)](https://github.com/SalvatoreITA/Calendar-Notify/releases)
[![license](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![maintainer](https://img.shields.io/badge/maintainer-Salvatore_Lentini_--_DomHouse.it-green.svg)](https://www.domhouse.it)

## 📖 Descrizione

Custom component per Home Assistant che legge i tuoi **calendari** e, quando un evento inizia, ti avvisa su **Google**, **Alexa** e con una **notifica push** sul telefono.

Scrivi il titolo dell'evento, scegli l'ora e basta: all'inizio dell'evento viene letto quel titolo. Si configura tutto da una sola schermata e la card per la plancia è già inclusa.

![Anteprima della card](images/preview.png)

**Indice:** [Caratteristiche](#caratteristiche) · [Requisiti](#requisiti) · [Installazione](#installazione) · [Configurazione](#configurazione) · [Come funziona](#funziona) · [Entità](#entita) · [Card](#card) · [Dal package YAML](#package) · [Problemi comuni](#problemi)

<a id="caratteristiche"></a>

## ✨ Caratteristiche

- **Più calendari** insieme: Google Calendar, calendario locale e qualsiasi altro presente in Home Assistant.
- **Google, Alexa e push**, ognuno con il suo interruttore.
- **Eventi sovrapposti o attaccati**: vengono annunciati tutti, senza perderne nessuno.
- **Eventi alla stessa ora**: un solo messaggio, così le voci non si accavallano.
- **Eventi di tutto il giorno** annunciati alle 8:00 e non a mezzanotte.
- **Nessun doppione** dopo un riavvio di Home Assistant.
- **Card inclusa**: si carica da sola, senza aggiungere risorse.
- **Tutto da interfaccia**: niente YAML, niente blueprint e niente automazioni da creare.

<a id="requisiti"></a>

## 📋 Requisiti

- Home Assistant **2024.12** o successivo.
- Almeno un **calendario** già presente in Home Assistant.
- *(Facoltativi, in base ai canali che usi)*: l'app Home Assistant per il push, un motore TTS per Google, [Alexa Media Player](https://github.com/alandtse/alexa_media_player) per Alexa.

<a id="installazione"></a>

## 📦 Installazione

### Opzione A — HACS (consigliata)

1. In HACS apri il menu **⋮ → Repository personalizzati**.
2. Incolla `https://github.com/SalvatoreITA/Calendar-Notify`, tipo **Integrazione**, poi **Aggiungi**.
3. Cerca **Calendar Notify**, installalo e **riavvia** Home Assistant.

### Opzione B — Manuale

1. Copia la cartella `custom_components/calendar_notify/` dentro `config/custom_components/`.
2. **Riavvia** Home Assistant.

<a id="configurazione"></a>

## ⚙️ Configurazione

Vai in **Impostazioni → Dispositivi e servizi → Aggiungi integrazione** e cerca **Calendar Notify**.

| Campo | Obbligatorio | Descrizione |
| ----- | ----- | ----- |
| **Nome** | Sì | Es. `Calendar Notify`: diventa parte degli entity_id. |
| **Calendari** | Sì | Uno o più calendari da leggere. |
| **Dispositivi Google** | No | Media player su cui annunciare. |
| **Voce per Google (motore TTS)** | Solo con Google | Il motore che legge il messaggio. |
| **Dispositivi Alexa** | No | Media player di Alexa Media Player. |
| **Dispositivi notifica push** | No | I telefoni con l'app Home Assistant. |
| **Altri servizi notifica push** | No | Per Telegram, gruppi notify e simili. Puoi scriverli anche senza `notify.`. |

Lascia vuoti i canali che non usi. Per cambiare qualcosa in un secondo momento usa **Configura**.

<a id="funziona"></a>

## 🔔 Come funziona

1. Crea un evento nel calendario, ad esempio `Dentista` alle 15:00.
2. Alle 15:00 Google e Alexa dicono *Dentista* e sul telefono arriva la notifica con lo stesso testo.

> ℹ️ Viene letto il **titolo**, così come lo scrivi. La descrizione non viene letta e il luogo si vede solo nella card.
>
> ℹ️ L'avviso parte **all'inizio** dell'evento. Se vuoi saperlo prima, metti l'evento prima.

<a id="entita"></a>

## 📊 Entità create

Esempio con nome `Calendar Notify`:

| Entità | Cosa indica |
| ----- | ----- |
| `sensor.calendar_notify_prossimo_evento` | Titolo del prossimo evento. Nell'attributo `eventi` trovi quelli dei prossimi 7 giorni. |
| `switch.calendar_notify_notifica_google` | Attiva o disattiva gli annunci su Google. |
| `switch.calendar_notify_notifica_alexa` | Attiva o disattiva gli annunci su Alexa. |
| `switch.calendar_notify_notifica_push` | Attiva o disattiva le notifiche push. |

<a id="card"></a>

## 🎨 Card Lovelace

La **DomHouse Calendar Card** è già dentro il custom component: non serve un altro repository e non devi aggiungere risorse.

Modifica la plancia → **Aggiungi scheda** → cerca **DomHouse Calendar Card**.

- **Agenda** divisa per giorni, con un colore per ogni calendario.
- **Evento in corso** evidenziato e luogo sotto al titolo.
- **Prossima notifica** sempre in vista.
- **Tasti Google, Alexa e Push** per accendere e spegnere i canali.
- **Editor grafico**, tema chiaro e scuro.

In YAML:

```yaml
type: custom:domhouse-calendar-card
entity: sensor.calendar_notify_prossimo_evento
titolo: Calendario Casa
giorni: 3
compatta: false
```

| Opzione | Obbligatoria | Default | Descrizione |
| ----- | ----- | ----- | ----- |
| `entity` | Sì | primo trovato | Il sensore *Prossimo evento* di Calendar Notify. |
| `titolo` | No | nome dell'integrazione | Titolo della card. |
| `giorni` | No | `3` | Giorni da mostrare, da 1 a 7. |
| `compatta` | No | `false` | Nasconde il luogo. |

<a id="package"></a>

## 🔁 Passaggio dal package YAML

Se usi il package **Calendar Notify 1.0** di DomHouse.it, rimuovi il file da `packages/`, riavvia, installa l'integrazione e scegli lo stesso calendario e gli stessi dispositivi. Gli interruttori ora sono `switch` e non più `input_boolean`: aggiornali nelle tue card.

<a id="problemi"></a>

## 🔧 Problemi comuni

- **Un canale non parte**: controlla che il suo interruttore sia acceso, poi guarda in **Impostazioni → Sistema → Log** e cerca `calendar_notify`.
- **Il push non arriva**: se hai rinominato il telefono in Home Assistant, il nome del servizio può essere diverso. Scrivilo a mano in *Altri servizi notifica push*.
- **L'evento appena creato non si vede**: i calendari online si aggiornano ogni tanto. Crealo con qualche minuto di anticipo.
- **Non trovo la card**: svuota la cache del browser o dell'app e ricarica la pagina (**Ctrl + F5**).

## ☕ Supporta il Progetto

Ogni piccolo supporto fa un'enorme differenza: mi aiuta a mantenere vivo l'entusiasmo e mi stimola a creare e condividere nuove soluzioni per la community. Grazie di cuore per il tuo aiuto! 🚀

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/salvatore_dh)

## 📄 Licenza

Distribuito con licenza [MIT](LICENSE).

## ❤️ Crediti
Sviluppato da [Salvatore Lentini - DomHouse.it](https://www.domhouse.it)
