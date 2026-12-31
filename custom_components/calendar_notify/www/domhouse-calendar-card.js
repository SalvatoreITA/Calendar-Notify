/*
 * DomHouse Calendar Card 3.0.1 - per Calendar Notify
 * Salvatore Lentini · DomHouse.it — www.domhouse.it
 */
const GIORNI = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
const COLORI = ["#3b82f6", "#ec4899", "#10b981", "#f59e0b", "#8b5cf6", "#ef4444", "#14b8a6", "#6366f1"];
const CANALI = [
  ["google", "mdi:google-assistant", "Google"],
  ["alexa", "mdi:speaker", "Alexa"],
  ["push", "mdi:cellphone-message", "Push"],
];
const PREDEFINITI = { giorni: 3, compatta: false };

const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pad = (n) => String(n).padStart(2, "0");
const hhmm = (d) => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
const stessoGiorno = (a, b) => a.toDateString() === b.toDateString();

class DomHouseCalendarCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }
  static getConfigElement() {
    return document.createElement("domhouse-calendar-card-editor");
  }
  static getStubConfig(hass) {
    const id = Object.keys(hass.states).find((e) => e.startsWith("sensor.") && hass.states[e].attributes.interruttori);
    return { entity: id || "", giorni: 3 };
  }
  setConfig(config) {
    this._config = { ...PREDEFINITI, ...config };
    this._firma = null;
    if (this._hass) this.hass = this._hass;
  }
  getCardSize() {
    return 3 + Number(this._config?.giorni || 3);
  }
  set hass(hass) {
    this._hass = hass;
    if (!this._config) return;
    const st = hass.states[this._config.entity];
    const sw = st?.attributes.interruttori || {};
    const firma = JSON.stringify([
      st?.attributes.eventi,
      CANALI.map(([c]) => hass.states[sw[c]]?.state),
      Math.floor(Date.now() / 60000),
    ]);
    if (firma === this._firma) return;
    this._firma = firma;
    this._render(st, sw);
  }

  _render(st, sw) {
    const c = this._config;
    if (!st) {
      this.shadowRoot.innerHTML = `<ha-card><div class="warn">Scegli il sensore "Prossimo evento" nella configurazione della card</div></ha-card>${this._css()}`;
      return;
    }
    const ora = new Date();
    const calendari = st.attributes.calendari || [];
    const colore = (cal) => COLORI[Math.max(0, calendari.indexOf(cal)) % COLORI.length];
    const eventi = (st.attributes.eventi || []).map((e) => ({ ...e, _i: new Date(e.inizio), _f: new Date(e.fine), _a: new Date(e.annuncio) }));
    const device = this._hass.entities?.[c.entity]?.device_id;
    const titolo = c.titolo || this._hass.devices?.[device]?.name || "Calendario";

    const attivi = CANALI.some(([k]) => this._hass.states[sw[k]]?.state === "on");
    const prossimo = eventi.filter((e) => e._a > ora).sort((a, b) => a._a - b._a)[0];
    const info = !attivi
      ? "Notifiche disattivate"
      : prossimo
      ? `<ha-icon icon="mdi:bell-ring-outline"></ha-icon>Prossima notifica ${
          stessoGiorno(prossimo._a, ora) ? "" : GIORNI[prossimo._a.getDay()].slice(0, 3) + " "
        }${hhmm(prossimo._a)}`
      : "Nessuna notifica in programma";

    let blocchi = "";
    for (let i = 0; i < (Number(c.giorni) || 3); i++) {
      const d = new Date(ora.getFullYear(), ora.getMonth(), ora.getDate() + i);
      const fine = new Date(ora.getFullYear(), ora.getMonth(), ora.getDate() + i + 1);
      const nome = i === 0 ? "Oggi" : i === 1 ? "Domani" : GIORNI[d.getDay()];
      const righe = eventi.filter((e) => e._i < fine && e._f > d).map((e) => this._riga(e, d, ora, colore)).join("");
      blocchi += `<div class="giorno"><div class="gh"><span>${nome}</span><small>${i < 2 ? GIORNI[d.getDay()] + " " : ""}${d.getDate()} ${
        MESI[d.getMonth()]
      }</small></div>${righe || `<div class="vuoto">Nessun evento</div>`}</div>`;
    }

    const chip = CANALI.filter(([k]) => sw[k])
      .map(([k, icona, nome]) => {
        const on = this._hass.states[sw[k]]?.state === "on";
        return `<button class="chip ${on ? "on" : ""}" aria-pressed="${on}" data-id="${esc(sw[k])}"><ha-icon icon="${icona}"></ha-icon>${nome}</button>`;
      })
      .join("");

    this.shadowRoot.innerHTML = `
      <ha-card>
        <div class="head">
          <div class="ico"><ha-icon icon="mdi:calendar-clock"></ha-icon></div>
          <div class="ht"><div class="nome">${esc(titolo)}</div><div class="sub">${info}</div></div>
        </div>
        <div class="chips">${chip}</div>
        <div class="agenda">${blocchi}</div>
      </ha-card>${this._css()}`;
    this.shadowRoot.querySelectorAll("[data-id]").forEach((b) =>
      b.addEventListener("click", () => this._hass.callService("switch", "toggle", { entity_id: b.dataset.id }))
    );
  }

  _riga(e, giorno, ora, colore) {
    const inCorso = e._i <= ora && ora < e._f;
    const orario = e.tutto_il_giorno
      ? `<span class="tutto">Tutto il<br>giorno</span>`
      : `<b>${stessoGiorno(e._i, giorno) ? hhmm(e._i) : "··"}</b><small>${stessoGiorno(e._f, giorno) ? hhmm(e._f) : ""}</small>`;
    return `<div class="ev ${inCorso ? "now" : ""}">
      <div class="ora">${orario}</div>
      <div class="bar" style="background:${colore(e.calendario)}"></div>
      <div class="txt"><div class="t">${esc(e.titolo)}${inCorso ? ` <span class="badge live">in corso</span>` : ""}</div>${
      e.luogo && !this._config.compatta ? `<div class="l"><ha-icon icon="mdi:map-marker"></ha-icon>${esc(e.luogo.split("\n")[0])}</div>` : ""
    }</div></div>`;
  }

  _css() {
    return `<style>
      ha-card{padding:16px;overflow:hidden;transition:opacity .3s}
      .warn{padding:8px;color:var(--error-color)}
      .head{display:flex;align-items:center;gap:12px}
      .ico{width:42px;height:42px;border-radius:12px;display:flex;align-items:center;justify-content:center;
        background:color-mix(in srgb,var(--primary-color) 15%,transparent);color:var(--primary-color)}
      .ht{flex:1;min-width:0}.nome{font-weight:600;font-size:1.1em}
      .sub{font-size:.85em;color:var(--secondary-text-color);display:flex;align-items:center;gap:4px}
      .sub ha-icon{--mdc-icon-size:15px}
      .chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
      .chip{display:flex;align-items:center;gap:5px;border:1px solid var(--divider-color);background:none;color:var(--secondary-text-color);
        border-radius:20px;padding:5px 11px;font:inherit;font-size:.85em;cursor:pointer;transition:all .2s}
      .chip ha-icon{--mdc-icon-size:17px}
      .chip.on{background:var(--primary-color);border-color:var(--primary-color);color:var(--text-primary-color,#fff)}
      .giorno{margin-top:12px}
      .gh{display:flex;align-items:baseline;gap:8px;font-weight:600;font-size:.8em;text-transform:uppercase;letter-spacing:.06em;
        color:var(--primary-color);border-bottom:1px solid var(--divider-color);padding-bottom:4px;margin-bottom:4px}
      .gh small{text-transform:none;letter-spacing:0;font-weight:400;color:var(--secondary-text-color)}
      .ev{display:flex;align-items:stretch;gap:10px;padding:6px 4px;border-radius:8px}
      .ev.now{background:color-mix(in srgb,var(--primary-color) 8%,transparent)}
      .ora{width:46px;text-align:right;display:flex;flex-direction:column;justify-content:center;font-size:.95em}
      .ora small{color:var(--secondary-text-color);font-size:.8em}
      .tutto{font-size:.72em;line-height:1.1;color:var(--secondary-text-color)}
      .bar{width:4px;border-radius:2px;flex:none}
      .txt{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center}
      .t{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
      .t ha-icon{--mdc-icon-size:15px;color:var(--secondary-text-color)}
      .l{font-size:.8em;color:var(--secondary-text-color);display:flex;align-items:center;gap:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
      .l ha-icon{--mdc-icon-size:14px}
      .badge{font-size:.7em;padding:1px 7px;border-radius:8px}
      .badge.live{background:var(--success-color,#10b981);color:#fff}
      .vuoto{font-size:.85em;color:var(--secondary-text-color);padding:4px 0 4px 56px;font-style:italic}
    </style>`;
  }
}

class DomHouseCalendarCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...PREDEFINITI, ...config };
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    this._render();
  }
  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.schema = [
        { name: "entity", required: true, selector: { entity: { filter: [{ integration: "calendar_notify", domain: "sensor" }] } } },
        { name: "titolo", selector: { text: {} } },
        { name: "giorni", selector: { number: { min: 1, max: 7, mode: "box" } } },
        { name: "compatta", selector: { boolean: {} } },
      ];
      const nomi = {
        entity: "Sensore Prossimo evento",
        titolo: "Titolo (opzionale)",
        giorni: "Giorni da mostrare",
        compatta: "Vista compatta (senza luogo)",
      };
      this._form.computeLabel = (s) => nomi[s.name];
      this._form.addEventListener("value-changed", (ev) => {
        this._config = ev.detail.value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      const credito = document.createElement("div");
      credito.textContent = "Salvatore Lentini · DomHouse.it";
      credito.style.cssText = "text-align:center;margin-top:18px;font-size:12px;color:var(--secondary-text-color)";
      this.append(this._form, credito);
    }
    this._form.hass = this._hass;
    this._form.data = this._config;
  }
}

if (!customElements.get("domhouse-calendar-card")) {
  customElements.define("domhouse-calendar-card", DomHouseCalendarCard);
  customElements.define("domhouse-calendar-card-editor", DomHouseCalendarCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "domhouse-calendar-card",
    name: "DomHouse Calendar Card",
    description: "Agenda e tasti Google, Alexa, Push · DomHouse.it",
    preview: true,
  });
}
