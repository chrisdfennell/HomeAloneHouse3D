// Every solid thing in the game. Lamps are baked into the vertex colors (r: always on, g: with the power, b: corner shade);
// the hand lamp and the lamp under the water are worked out here. Geometry drawn upside down below y = 0 is the "reflection".
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

uniform sampler2D tex : source_color, filter_nearest, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float emit = 0.0;
uniform float flood = 0.0;
uniform float power = 0.0;
uniform vec3 lamp_pos;
uniform vec3 lamp_dir = vec3(0.0, 0.0, -1.0);
uniform float lamp_on = 0.0;
uniform vec3 him_pos;
uniform float him_glow = 0.0;
uniform float t = 0.0;

varying vec3 wp;
varying vec3 wn;
varying float mirrored;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0)), f.x), f.y);
}

void vertex() {
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	mirrored = MODEL_MATRIX[1][1] < 0.0 ? 1.0 : 0.0;
	wp = w.xyz;
	if (mirrored > 0.5) {
		float a = min(-w.y, 1.5) * 0.035;
		w.x += sin(t * 1.3 + w.y * 3.0 + w.z) * a;
		w.z += cos(t * 1.1 + w.y * 2.6 + w.x) * a;
		wp.y = -wp.y;
		wn.y = -wn.y;
	}
	VERTEX = (inverse(MODEL_MATRIX) * w).xyz;
}

void fragment() {
	if (flood > 0.0 && noise(wp.xz * 0.8) * 0.7 + noise(wp.xz * 3.1) * 0.3 < flood) discard;
	vec3 c = texture(tex, UV).rgb * tint;
	vec3 n = normalize(wn);
	vec3 l = vec3(0.016, 0.022, 0.028);
	l += COLOR.r * vec3(0.42, 0.58, 0.56);
	l += COLOR.g * power * vec3(0.86, 0.57, 0.27);
	vec3 d = lamp_pos - wp;
	float len = max(length(d), 0.05);
	d /= len;
	float spot = smoothstep(0.80, 0.965, dot(-d, lamp_dir)) + 0.10;
	l += lamp_on * spot * (0.25 + 0.75 * abs(dot(n, d))) * vec3(1.0, 0.88, 0.66) * 1.2 / (1.0 + len * len * 0.045);
	if (mirrored > 0.5) {
		vec3 h = him_pos + vec3(0.0, 1.25, 0.0) - wp;
		float hl = max(length(h), 0.3);
		l += him_glow * vec3(0.75, 1.0, 0.62) * (0.35 + 0.65 * abs(dot(n, h / hl))) * 1.7 / (1.0 + hl * hl * 0.55);
		l *= 0.85;
	}
	l *= COLOR.b;
	float far = length(VERTEX);
	c = c * l * exp(-far * 0.035) + c * emit;
	ALBEDO = c;
}
