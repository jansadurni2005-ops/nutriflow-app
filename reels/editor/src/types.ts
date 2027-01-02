export type Word = {
  text: string;
  start: number; // segundos (audio ya sin silencios)
  end: number;
  emph?: 0 | 1 | 2; // 1 = más grande, 2 = más grande + ROJO
};

export type Shot = {
  src: string; // ruta dentro de public/, p. ej. lib/c045.mp4
  from: number; // segundo del reel en el que entra
  dur: number; // duración en el reel (s)
  clipStart: number; // segundo del clip original donde empieza
  rate: number; // velocidad (0.5 = cámara lenta)
  zoom: number; // zoom base (1 = encuadre completo)
  x: number; // foco horizontal 0..1 (0.5 = centro)
  y: number; // foco vertical 0..1
  kb: 'in' | 'out' | 'none'; // ken burns sutil
  mirror?: boolean;
  punch?: boolean; // false = corte limpio, sin zoom de entrada
};

export type Box =
  | {type: 'chip'; text: string; sub?: string; at: number; until: number; side?: 'left' | 'right'}
  | {type: 'check'; title?: string; items: {text: string; at: number}[]; at: number; until: number; mark?: 'check' | 'x'}
  | {type: 'protocolo'; keyword: string; at: number; until: number};

export type ReelProps = {
  id: string;
  voice: string; // ruta dentro de public/
  music?: string;
  musicVolume?: number;
  duration: number; // s
  words: Word[];
  shots: Shot[];
  boxes: Box[];
  textos?: Texto[]; // título fijo con letra tipo Instagram (opcional)
  capTop?: number; // posición de los subtítulos (por defecto 1110); centro = capTop + 200
  capStyle?: 'anton' | 'ig'; // 'ig' = subtítulos aesthetic (minúscula, letra limpia, cursiva en palabras clave)
  capY?: number; // centro vertical de los subtítulos 'ig'
  overlay?: boolean; // true = solo textos sobre fondo transparente (para montar encima del vídeo HDR original)
};

// Reels de solo texto (sin voz): tarjetas que se suceden sobre el b-roll.
export type Card =
  | {type: 'hook'; text: string; sub?: string; at: number; until: number}
  | {type: 'beat'; text: string; at: number; until: number}
  | {type: 'reveal'; pre?: string; text: string; at: number; until: number}
  | {type: 'cuenta'; text?: string; at: number; until: number}
  | {type: 'pin'; text: string; at: number; until: number};

export type TextoProps = {
  id: string;
  duration: number; // s
  shots: Shot[];
  cards: Card[];
  boxes: Box[];
};

// Reels "frase" (estilo de Jan): uno o pocos clips + una frase con letra tipo Instagram, sin animaciones.
export type Texto = {
  text: string;
  at: number;
  until: number;
  font: 'sans' | 'serif' | 'times';
  size: number;
  y: number; // centro vertical (px)
  weight?: number;
  color?: string;
  outline?: string;
  shadow?: boolean;
  lineHeight?: number;
  tracking?: number;
  maxWidth?: number;
  halo?: boolean | 'fuerte'; // sombra más fuerte para fondos claros y con mucho detalle (hojas, cielo); 'fuerte' = aún más (bosque)
  caja?: string; // fondo tipo Instagram «clásico con fondo»: color de la caja detrás de cada línea (texto oscuro encima)
  dx?: number; // desplazamiento horizontal del bloque (px), para esquivar zonas claras
};

export type FraseProps = {id: string; duration: number; shots: Shot[]; textos: Texto[]; overlay?: boolean};
