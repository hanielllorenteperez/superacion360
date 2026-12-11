import React from "react";
import { Composition, registerRoot } from "remotion";
import { Frase } from "./Frase";

const Raiz: React.FC = () => (
  <Composition id="Frase" component={Frase} fps={30} width={1080} height={1920} durationInFrames={300}
    defaultProps={{ id: "mar", palabras: [] as any[], dura: 10, ctaDesde: 8, fondos: [{ f: "mar", dur: 11 }], musica: "rumination", estilo: { subs: "karaoke", gancho: "caja", grade: "natural", acento: "oro", zoom: "entra", barra: "arriba" } }}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.round(props.dura * 30) })} />
);
registerRoot(Raiz);
