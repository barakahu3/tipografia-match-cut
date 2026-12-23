// Espaço para cenas próprias: { nome: Componente }. `Hud` é um selo fixo opcional.
import React from "react";
import type { CenaC, PlanoC } from "./Cinema";
type Pr = { p: PlanoC; c: CenaC; f: number; g: number };
export const VIAGEM: Record<never, React.FC<Pr>> = {};
export const Hud: React.FC<Omit<Pr, "g">> = () => null;
