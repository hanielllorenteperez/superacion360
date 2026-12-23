// Estilo Superación360 (profesional y variado): cada vídeo trae su propio estilo de subtítulos, gancho,
// color de cine y acento (armar.py los reparte sin repetir). Tomas con zoom lento y fundidos, barra de
// progreso y llamada a suscribirse.
import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SANS = "Arial, 'Liberation Sans', Helvetica, sans-serif";
const SERIF = "Georgia, 'Liberation Serif', 'Times New Roman', serif";
const FADE = 15;

type W = { p: string; a: number; b: number };
export type Estilo = { subs: string; gancho: string; grade: string; acento: string; zoom: string; barra: string };

const ACENTOS: Record<string, string> = { oro: "#ffd34d", cian: "#5ce1ff", coral: "#ff7a59", lila: "#c9a0ff" };
const GRADES: Record<string, { filtro: string; velo: string }> = {
  natural: { filtro: "contrast(1.08) saturate(1.1) brightness(0.92)", velo: "rgba(0,0,0,0)" },
  calido: { filtro: "contrast(1.1) saturate(1.15) brightness(0.92) sepia(0.2)", velo: "rgba(255,150,60,0.08)" },
  frio: { filtro: "contrast(1.1) saturate(1.05) brightness(0.9) hue-rotate(-6deg)", velo: "rgba(30,80,160,0.14)" },
  dorado: { filtro: "contrast(1.12) saturate(1.3) brightness(0.95) sepia(0.3)", velo: "rgba(255,190,70,0.1)" },
};

// grupos de n palabras (corta también en la puntuación)
const grupos = (palabras: W[], n: number) => {
  const out: W[][] = [[]];
  palabras.forEach((w) => {
    out[out.length - 1].push(w);
    if (/[.,:;!?]$/.test(w.p) || out[out.length - 1].length >= n) out.push([]);
  });
  return out.filter((g) => g.length);
};

const Toma: React.FC<{ f: string; dur: number; largo: number; n: number; filtro: string; zoom: string }> = ({ f, dur, largo, n, filtro, zoom }) => {
  const fr = useCurrentFrame();
  const { fps } = useVideoConfig();
  const op = n === 0 ? 1 : interpolate(fr, [0, FADE], [0, 1], clamp);
  const k = fr / largo;
  const esc = zoom === "sale" ? 1.13 - 0.1 * k : 1.03 + 0.1 * k;
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <div style={{ width: "100%", height: "100%", transform: `scale(${esc})`, transformOrigin: n % 2 ? "40% 60%" : "60% 40%" }}>
        <OffthreadVideo muted playbackRate={Math.min(1, (dur - 0.2) / (largo / fps))} src={staticFile(`fondos/${f}.mp4`)}
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: filtro }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- GANCHOS (primera frase) ----------
const Gancho: React.FC<{ tipo: string; palabras: W[]; acento: string; s: number; f: number; fps: number }> = ({ tipo, palabras, acento, s, f, fps }) => {
  const entra = spring({ frame: f - 3, fps, config: { damping: 13, stiffness: 150 } });
  if (tipo === "titular") {
    return (
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 300 }}>
        <div style={{ width: 920, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 122, lineHeight: 1.08, textTransform: "uppercase" }}>
          {palabras.map((w, i) => {
            const e = spring({ frame: f - Math.round(w.a * fps), fps, config: { damping: 10, stiffness: 200 } });
            return (
              <span key={i} style={{ display: "inline-block", margin: "0 16px", color: i === palabras.length - 1 ? acento : "#fff", opacity: s >= w.a - 0.05 ? 1 : 0,
                transform: `scale(${0.7 + 0.3 * Math.min(1, e)})`, WebkitTextStroke: "12px #000", paintOrder: "stroke fill", textShadow: "0 10px 30px rgba(0,0,0,.6)" }}>{w.p.replace(/[.!?]$/, "")}</span>
            );
          })}
        </div>
        <div style={{ width: 360 * entra, height: 14, background: acento, borderRadius: 7, marginTop: 30, boxShadow: "0 6px 20px rgba(0,0,0,.5)" }} />
      </AbsoluteFill>
    );
  }
  if (tipo === "nota") {
    return (
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 260 }}>
        <div style={{ position: "relative", transform: `rotate(-2.5deg) scale(${0.85 + 0.15 * entra})` }}>
          <div style={{ position: "absolute", top: -34, left: "50%", marginLeft: -110, width: 220, height: 64, background: "rgba(225,220,195,.85)", transform: "rotate(2deg)",
            boxShadow: "0 3px 10px rgba(0,0,0,.25)" }} />
          <div style={{ background: "#fbf6ea", padding: "74px 60px 62px", width: 800, textAlign: "center", boxShadow: "0 22px 60px rgba(0,0,0,.5)",
            fontFamily: SERIF, fontWeight: 700, fontSize: 90, lineHeight: 1.18, color: "#2b2118" }}>
            {palabras.map((w, i) => (<span key={i} style={{ opacity: s >= w.a - 0.05 ? 1 : 0.18 }}>{w.p} </span>))}
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (tipo === "comillas") {
    return (
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 240 }}>
        <div style={{ width: 860, textAlign: "center", opacity: entra, transform: `translateY(${(1 - entra) * 40}px)` }}>
          <div style={{ fontFamily: SERIF, fontSize: 330, lineHeight: 0.7, color: acento, textShadow: "0 8px 30px rgba(0,0,0,.5)", height: 150 }}>“</div>
          <div style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 700, fontSize: 98, lineHeight: 1.16, color: "#fff", textShadow: "0 6px 26px rgba(0,0,0,.8)" }}>
            {palabras.map((w, i) => (<span key={i} style={{ opacity: s >= w.a - 0.05 ? 1 : 0.25 }}>{w.p} </span>))}
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  // caja blanca (como sus vídeos)
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 300 }}>
      <div style={{ background: "#fff", borderRadius: 52, padding: "46px 58px", maxWidth: 880, textAlign: "center", boxShadow: "0 18px 50px rgba(0,0,0,.45)",
        transform: `scale(${0.85 + 0.15 * entra})`, fontFamily: SANS, fontWeight: 800, fontSize: 88, lineHeight: 1.15 }}>
        {palabras.map((w, i) => (<span key={i} style={{ color: s >= w.a - 0.05 ? "#111" : "#c8c8c8" }}>{w.p} </span>))}
      </div>
    </AbsoluteFill>
  );
};

// ---------- SUBTÍTULOS ----------
const Subs: React.FC<{ tipo: string; resto: W[]; acento: string; s: number; f: number; fps: number }> = ({ tipo, resto, acento, s, f, fps }) => {
  const n = tipo === "caja" || tipo === "cine" ? 5 : 3;
  const gs = grupos(resto, n);
  const g = [...gs].reverse().find((x) => s >= x[0].a - 0.05);
  if (!g) return null;
  const limpia = (p: string) => p.replace(/[.,:;!?]$/, "");

  if (tipo === "pildora") {
    return (
      <div style={{ position: "absolute", left: 40, right: 40, top: 1040, display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "center", rowGap: 8,
        fontFamily: SANS, fontWeight: 900, fontSize: 104, textAlign: "center" }}>
        {g.map((w) => {
          const act = s >= w.a - 0.03 && s < w.b + 0.12;
          const e = act ? spring({ frame: f - Math.round(w.a * fps), fps, config: { damping: 10, stiffness: 230 } }) : 1;
          return (
            <span key={w.a} style={{ display: "inline-block", margin: "0 12px", padding: "2px 30px 8px", borderRadius: 34,
              background: act ? acento : "transparent", color: act ? "#111" : s >= w.a ? "#fff" : "rgba(255,255,255,.4)",
              transform: `scale(${act ? 1 + 0.08 * Math.min(1, e) : 1})`, textShadow: act ? "none" : "0 6px 20px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.8)" }}>{limpia(w.p)}</span>
          );
        })}
      </div>
    );
  }
  if (tipo === "caja") {
    return (
      <div style={{ position: "absolute", left: 0, right: 0, top: 1000, display: "flex", justifyContent: "center" }}>
        <div style={{ background: "rgba(255,255,255,.96)", borderRadius: 44, padding: "34px 50px", maxWidth: 880, textAlign: "center", boxShadow: "0 14px 44px rgba(0,0,0,.45)",
          fontFamily: SANS, fontWeight: 800, fontSize: 78, lineHeight: 1.18 }}>
          {g.map((w) => (<span key={w.a} style={{ color: s >= w.a - 0.05 ? "#111" : "#c4c4c4" }}>{w.p} </span>))}
        </div>
      </div>
    );
  }
  if (tipo === "cine") {
    return (
      <div style={{ position: "absolute", left: 70, right: 70, top: 1010, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontWeight: 700, fontSize: 94, lineHeight: 1.2 }}>
        <div style={{ width: 120, height: 6, background: acento, borderRadius: 3, margin: "0 auto 34px" }} />
        {g.map((w) => {
          const o = interpolate(s, [w.a - 0.05, w.a + 0.2], [0.15, 1], clamp);
          return (<span key={w.a} style={{ color: "#fff", opacity: o, textShadow: "0 6px 26px rgba(0,0,0,.9), 0 0 6px rgba(0,0,0,.7)" }}>{w.p} </span>);
        })}
      </div>
    );
  }
  // karaoke con palabra activa en el color de acento
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 1060, display: "flex", flexWrap: "wrap", justifyContent: "center", fontFamily: SANS, fontWeight: 900,
      fontSize: 108, lineHeight: 1.15, textTransform: "uppercase", textAlign: "center" }}>
      {g.map((w) => {
        const act = s >= w.a - 0.03 && s < w.b + 0.12;
        const e = act ? spring({ frame: f - Math.round(w.a * fps), fps, config: { damping: 9, stiffness: 220 } }) : 1;
        return (
          <span key={w.a} style={{ display: "inline-block", margin: "0 38px", color: s >= w.a - 0.03 ? (act ? acento : "#fff") : "rgba(255,255,255,.35)",
            transform: `scale(${act ? 1 + 0.1 * Math.min(1, e) : 1})`, WebkitTextStroke: "11px #000", paintOrder: "stroke fill", textShadow: "0 8px 24px rgba(0,0,0,.6)" }}>{limpia(w.p)}</span>
        );
      })}
    </div>
  );
};

// ---------- FORMATOS: etiqueta arriba (reto / pregunta) y número grande (lista de 3) ----------
const ETIQUETA: Record<string, string> = { reto: "RETO DE HOY", pregunta: "PREGUNTA PARA TI", lista: "3 IDEAS" };
const ORDEN = ["Primero,", "Segundo,", "Tercero,"];

const Etiqueta: React.FC<{ texto: string; acento: string; f: number; fps: number }> = ({ texto, acento, f, fps }) => {
  const e = spring({ frame: f - 4, fps, config: { damping: 13 } });
  return (
    <div style={{ position: "absolute", top: 172, width: "100%", display: "flex", justifyContent: "center", opacity: e, transform: `translateY(${(1 - e) * -40}px)` }}>
      <div style={{ background: acento, color: "#111", borderRadius: 999, padding: "14px 44px", fontFamily: SANS, fontWeight: 900, fontSize: 46, letterSpacing: 3, boxShadow: "0 10px 30px rgba(0,0,0,.45)" }}>{texto}</div>
    </div>
  );
};

const Numero: React.FC<{ palabras: W[]; hasta: number; acento: string; s: number; f: number; fps: number }> = ({ palabras, hasta, acento, s, f, fps }) => {
  const marcas = ORDEN.map((o) => palabras.find((w) => w.p === o)?.a ?? Infinity);
  const k = marcas.filter((a) => s >= a - 0.1).length;
  if (!k || s >= hasta) return null;
  const e = spring({ frame: f - Math.round((marcas[k - 1] - 0.1) * fps), fps, config: { damping: 11, stiffness: 160 } });
  return (
    <div style={{ position: "absolute", top: 560, width: "100%", display: "flex", justifyContent: "center" }}>
      <div style={{ width: 300, height: 300, borderRadius: 150, border: `14px solid ${acento}`, background: "rgba(0,0,0,.45)", display: "flex", justifyContent: "center", alignItems: "center",
        fontFamily: SANS, fontWeight: 900, fontSize: 200, color: "#fff", transform: `scale(${0.5 + 0.5 * e})`, opacity: Math.min(1, e), boxShadow: "0 14px 44px rgba(0,0,0,.5)" }}>{k}</div>
    </div>
  );
};

export const Frase: React.FC<{ id: string; palabras: W[]; dura: number; ctaDesde: number; fondos: { f: string; dur: number }[]; musica: string; estilo: Estilo; formato?: string }> = ({
  palabras, ctaDesde, fondos, musica, id, estilo, formato = "frase",
}) => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const tramo = Math.ceil(durationInFrames / fondos.length);
  const acento = ACENTOS[estilo.acento] ?? ACENTOS.oro;
  const grade = GRADES[estilo.grade] ?? GRADES.natural;

  const finGancho = palabras.findIndex((w) => /[.!?]$/.test(w.p));
  const gancho = palabras.slice(0, finGancho + 1);
  const tGancho = gancho.length ? gancho[gancho.length - 1].b + 0.35 : 0;
  const resto = palabras.filter((w) => w.a >= tGancho - 0.4);
  const enGancho = s < tGancho;
  const enCta = s >= ctaDesde - 0.2;
  const salidaG = interpolate(s, [tGancho - 0.25, tGancho], [1, 0], clamp);

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {fondos.map((fo, i) => (
        <Sequence key={i} from={Math.max(0, i * tramo - (i ? FADE : 0))} durationInFrames={tramo + (i ? FADE : 0)}>
          <Toma f={fo.f} dur={fo.dur} largo={tramo + FADE} n={i} filtro={grade.filtro} zoom={estilo.zoom} />
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: grade.velo }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.5) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 50%, rgba(0,0,0,.65) 100%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)" }} />

      <div style={{ position: "absolute", [estilo.barra === "abajo" ? "bottom" : "top"]: 0, left: 0, height: 10, width: `${(f / durationInFrames) * 100}%`, background: acento }} />
      <div style={{ position: "absolute", top: 90, width: "100%", textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 40, letterSpacing: 6,
        color: "rgba(255,255,255,.88)", textShadow: "0 2px 12px rgba(0,0,0,.7)" }}>SUPERACIÓN <span style={{ color: acento }}>360</span></div>

      {ETIQUETA[formato] && <Etiqueta texto={ETIQUETA[formato]} acento={acento} f={f} fps={fps} />}
      {formato === "lista" && !enGancho && <Numero palabras={palabras} hasta={ctaDesde - 0.3} acento={acento} s={s} f={f} fps={fps} />}

      {enGancho && (<AbsoluteFill style={{ opacity: salidaG }}><Gancho tipo={estilo.gancho} palabras={gancho} acento={acento} s={s} f={f} fps={fps} /></AbsoluteFill>)}
      {!enGancho && <Subs tipo={estilo.subs} resto={resto} acento={acento} s={s} f={f} fps={fps} />}

      {enCta && (() => {
        const e = spring({ frame: f - Math.round((ctaDesde - 0.2) * fps), fps, config: { damping: 11 } });
        return (
          <div style={{ position: "absolute", left: 0, right: 0, top: 1500, display: "flex", flexDirection: "column", alignItems: "center", gap: 26, transform: `translateY(${(1 - e) * 140}px)`, opacity: e }}>
            <div style={{ background: "#ff1f1f", color: "#fff", borderRadius: 999, padding: "28px 74px", fontFamily: SANS, fontWeight: 900, fontSize: 70,
              boxShadow: "0 14px 40px rgba(0,0,0,.5)", transform: `scale(${1 + 0.05 * Math.sin(f / 5)})` }}><svg width="64" height="64" viewBox="0 0 24 24" style={{ verticalAlign: "-10px", marginRight: 18 }}><path fill="#fff" d="M12 22a2.5 2.5 0 0 0 2.4-2h-4.8A2.5 2.5 0 0 0 12 22zm7-6v-5c0-3.1-1.6-5.6-4.5-6.3V4a2.5 2.5 0 0 0-5 0v.7C6.6 5.4 5 7.9 5 11v5l-2 2v1h18v-1l-2-2z"/></svg>SUSCRÍBETE</div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, color: "#fff", textShadow: "0 3px 14px rgba(0,0,0,.8)" }}>@superacion360grados</div>
          </div>
        );
      })()}

      <Audio src={staticFile(`frases/${id}.wav`)} />
      <Audio loop src={staticFile(`musica/${musica}.mp3`)} volume={(x) => interpolate(x, [0, 20, durationInFrames - 30, durationInFrames], [0, 1, 1, 0], clamp)} />
    </AbsoluteFill>
  );
};
