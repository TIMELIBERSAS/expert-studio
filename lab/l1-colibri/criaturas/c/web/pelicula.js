// ES-0034 — sombreado propio de pluma: base oscura de melanina + reflejo estructural aproximado, anisótropo por barbas.
// Sin emisión: todo lo que se ve es luz reflejada. Índice, grosor y paleta de puntas: juicio propio, sin fuente.
// Variantes por #define:
//   MODESTO   normal y datos por pluma leídos de textura (malla lisa o pluma con mapa de barbas); exige atributo tangent
//   RAQUIS_T  el raquis sigue la tangente (pluma larga); sin él, las escamas del parche apuntan a −bitangente
//   TARJETA   recorte por máscara (sin mezcla alfa)

export const VERTICE = /* glsl */`
#ifdef MODESTO
attribute vec4 tangent;
varying vec3 vB;
#else
attribute float aAzar;
#endif
varying vec3 vN;
varying vec3 vT;
varying vec3 vPosW;
varying vec2 vUv;
varying float vAzar;
void main() {
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
  m = modelMatrix * instanceMatrix;
  #endif
  vec4 wp = m * vec4(position, 1.0);
  vN = normalize(mat3(m) * normal);
  #ifdef MODESTO
  vT = normalize(mat3(m) * tangent.xyz);
  vB = cross(vN, vT) * tangent.w;
  vAzar = 0.5;
  #else
  vT = normalize(mat3(m) * vec3(1.0, 0.0, 0.0)); // raquis: +X local de la pluma
  vAzar = aAzar;
  #endif
  vPosW = wp.xyz;
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

export const FRAGMENTO = /* glsl */`
uniform vec3 uLuzDir[2];
uniform vec3 uLuzCol[2];
uniform vec3 uBase;
uniform float uGrosor;   // nm
uniform float uCapas;    // más capas = pico espectral más estrecho
uniform float uInclina;  // rad: la lámina de la bárbula está girada ~20° respecto al plano de la pluma («persiana»)
uniform float uPunta;    // cuánto viran a violeta y lila las puntas
#ifdef MODESTO
uniform sampler2D uNormal;
uniform sampler2D uDatos;
varying vec3 vB;
#endif
#ifdef TARJETA
uniform sampler2D uMascara;
#endif
varying vec3 vN;
varying vec3 vT;
varying vec3 vPosW;
varying vec2 vUv;
varying float vAzar;

// Interferencia de dos haces en una lámina; el exponente imita el apilado de capas (pico más estrecho).
// Al inclinar, el pico se va a longitudes cortas: cian-cobalto de frente, ultramar y violeta en rasante.
vec3 pelicula(float cosT, float d) {
  const float n = 1.5;
  float cosTt = sqrt(1.0 - (1.0 - cosT * cosT) / (n * n));
  vec3 fase = 6.2831853 * (2.0 * n * d * cosTt) / vec3(620.0, 535.0, 455.0);
  return pow(0.5 + 0.5 * cos(fase), vec3(uCapas));
}

void main() {
  #ifdef TARJETA
  if (texture2D(uMascara, vUv).g < 0.5) discard;
  #endif
  vec3 N = normalize(vN);
  vec3 T = normalize(vT);
  float azar = vAzar;
  float lado = vUv.y - 0.5;
  float avance = vUv.x;
  #ifdef MODESTO
  vec3 nm = texture2D(uNormal, vUv).xyz * 2.0 - 1.0;
  vec4 dt = texture2D(uDatos, vUv);
  vec3 Bv = normalize(vB);
  if (!gl_FrontFacing) { N = -N; }
  N = normalize(T * nm.x + Bv * nm.y + N * nm.z);
  #ifndef RAQUIS_T
  T = -Bv;
  #endif
  lado = dt.r - 0.5; azar = dt.g; avance = dt.b;
  #else
  if (!gl_FrontFacing) N = -N;
  #endif
  T = normalize(T - N * dot(T, N));
  vec3 S = cross(N, T);
  float tau = uInclina + (azar - 0.5) * 0.5;         // cada pluma es una faceta: el destello se rompe
  vec3 Nf = normalize(N * cos(tau) + T * sin(tau));
  vec3 barba = normalize(T * 0.82 + S * 0.57 * (lado < 0.0 ? -1.0 : 1.0));
  barba = normalize(barba - Nf * dot(barba, Nf));
  vec3 perp = cross(Nf, barba);
  vec3 V = normalize(cameraPosition - vPosW);
  float d = uGrosor * (1.0 + (azar - 0.5) * 0.10);
  float punta = uPunta * smoothstep(0.5, 1.0, avance);
  // Para que cada pluma se lea aunque no destelle: satinado ultramar ancho y débil, y un filo en su borde libre.
  float filo = smoothstep(0.72, 1.0, max(abs(lado) * 2.0, avance));
  vec3 saten = mix(vec3(0.03, 0.09, 0.42), vec3(0.20, 0.10, 0.42), punta) * (0.55 + 0.9 * filo);
  vec3 col = vec3(0.0);
  for (int i = 0; i < 2; i++) {
    vec3 L = normalize(uLuzDir[i]);
    vec3 H = normalize(L + V);
    float nl = max(dot(N, L), 0.0);
    float nlf = max(dot(Nf, L), 0.0);
    // lóbulo estrecho y anisótropo: fino a lo largo de la barba, más abierto a través
    float hx = dot(H, barba) / 0.10, hy = dot(H, perp) / 0.26, hn = dot(H, Nf);
    float D = 1.0 / (3.14159 * 0.10 * 0.26 * pow(hx * hx + hy * hy + hn * hn, 2.0));
    vec3 F = pelicula(max(dot(V, H), 0.0), d);
    F = mix(F, dot(F, vec3(0.2, 0.3, 0.5)) * vec3(1.25, 0.62, 1.5), punta); // puntas a violeta y lila
    col += uLuzCol[i] * saten * nl * pow(max(dot(N, H), 0.0), 10.0);
    col += uLuzCol[i] * (uBase * nl * 0.318 + F * D * nlf * 0.25 / max(0.3, max(dot(N, V), 0.0) + nlf) * step(0.0, hn));
  }
  col *= mix(0.25, 1.0, smoothstep(0.0, 0.6, avance)); // la raíz queda bajo la pluma de encima
  col += uBase * 0.02;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
