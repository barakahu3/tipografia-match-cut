import { Composition, Still } from "remotion";
import { Capa, Filme, Plano, Story } from "./Filme";
import { CapaCinema, Cinema, PlanoC } from "./Cinema";
import exemplo from "../dados/exemplo-colecao.json";

const vazio = { ...(exemplo as unknown as Plano), total: 30, minis: [] } as Plano;
export const Root: React.FC = () => (
  <><Still id="CapaCinema" component={CapaCinema} width={1080} height={1920} defaultProps={{ plano: { total: 30 } as PlanoC }} />
  <Composition id="Cinema" component={Cinema} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{ plano: { total: 30 } as PlanoC }} calculateMetadata={({ props }) => ({ durationInFrames: props.plano.total })} />
  <Still id="Capa" component={Capa} width={1080} height={1920} defaultProps={{ plano: vazio }} />
  <Composition id="Story" component={Story} width={1080} height={1920} fps={30} durationInFrames={90} defaultProps={{ plano: vazio, corte: 30 }}
    calculateMetadata={({ props }) => { // corta no fim da última cena que termina até 7 s
      const corte = Math.max(30, ...props.plano.cenas.map((c) => c.inicio + c.dur).filter((q) => q <= 210)); return { durationInFrames: corte + 90, props: { ...props, corte } }; }} />
  <Composition id="Filme" component={Filme} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{ plano: vazio }}
    calculateMetadata={({ props }) => ({ durationInFrames: props.plano.total })} /></>
);
