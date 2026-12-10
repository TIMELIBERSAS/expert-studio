// ES-0034 — sombreado propio de pluma: base oscura de melanina + reflejo de película delgada, anisótropo por barbas.
// Sin emisión: todo lo que se ve es luz reflejada. Índice y grosor: juicio propio, sin fuente verificada.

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
uniform float uInclina;  // rad: la lámina de la bárbula está girada respecto al plano de la pluma
#ifdef MODESTO
uniform sampler2D uNormal;
uniform sampler2D uDatos;
varying vec3 vB;
#endif
varying vec3 vN;
varying vec3 vT;
varying vec3 vPosW;
varying vec2 vUv;
varying float vAzar;

// Interferencia de dos haces en una lámina; el exponente imita el apilado de capas.
vec3 pelicula(float cosT, float d) {
  const float n = 1.5;
  float cosTt = sqrt(1.0 - (1.0 - cosT * cosT) / (n * n));
  vec3 fase = 6.2831853 * (2.0 * n * d * cosTt) / vec3(620.0, 535.0, 455.0);
  return pow(0.5 + 0.5 * cos(fase), vec3(uCapas));
}

void main() {
  vec3 N = normalize(vN);
  vec3 T = normalize(vT);
  float azar = vAzar;
  float lado = vUv.y - 0.5;
  float avance = vUv.x;
  #ifdef MODESTO
  vec3 nm = texture2D(uNormal, vUv).xyz * 2.0 - 1.0;
  vec4 dt = texture2D(uDatos, vUv);
  vec3 Bv = normalize(vB);
  N = normalize(T * nm.x + Bv * nm.y + N * nm.z);
  T = -Bv;
  lado = dt.r - 0.5; azar = dt.g; avance = dt.b;
  #else
  if (!gl_FrontFacing) N = -N;
  #endif
  #ifdef TARJETA
  // recorte simple por la forma de la pluma (misma curva que la geometría); sin mezcla alfa
  float uu = clamp(0.02 + 0.975 * vUv.x, 0.02, 0.995);
  if (abs(lado) * 2.0 > pow(uu, 0.55) * pow(1.0 - uu, 0.26) / 0.601) discard;
  #endif
  T = normalize(T - N * dot(T, N));
  vec3 S = cross(N, T);
  float tau = uInclina + (azar - 0.5) * 0.24;        // cada pluma es una faceta: el destello se rompe
  vec3 Nf = normalize(N * cos(tau) + T * sin(tau));
  vec3 barba = normalize(T * 0.82 + S * 0.57 * (lado < 0.0 ? -1.0 : 1.0));
  barba = normalize(barba - Nf * dot(barba, Nf));
  vec3 perp = cross(Nf, barba);
  vec3 V = normalize(cameraPosition - vPosW);
  float d = uGrosor * (1.0 + (azar - 0.5) * 0.10);
  vec3 col = vec3(0.0);
  for (int i = 0; i < 2; i++) {
    vec3 L = normalize(uLuzDir[i]);
    vec3 H = normalize(L + V);
    float nl = max(dot(N, L), 0.0);
    float nlf = max(dot(Nf, L), 0.0);
    float hx = dot(H, barba) / 0.16, hy = dot(H, perp) / 0.5, hn = dot(H, Nf);
    float D = 1.0 / (3.14159 * 0.16 * 0.5 * pow(hx * hx + hy * hy + hn * hn, 2.0));
    vec3 F = pelicula(max(dot(V, H), 0.0), d);
    col += uLuzCol[i] * (uBase * nl * 0.318 + F * D * nlf * 0.25 / max(0.3, max(dot(N, V), 0.0) + nlf) * step(0.0, hn));
  }
  col *= mix(0.25, 1.0, smoothstep(0.0, 0.6, avance)); // la raíz queda bajo la pluma de encima
  col += uBase * 0.02;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
