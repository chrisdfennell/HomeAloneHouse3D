// The skin of the water. What shows through it is the room built a second time, upside down.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec3 lamp_pos;
uniform vec3 lamp_dir = vec3(0.0, 0.0, -1.0);
uniform float lamp_on = 0.0;
uniform float power = 0.0;
uniform float t = 0.0;
uniform vec4 rings[8]; // x, z, age, strength
varying vec3 wp;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec3 to = CAMERA_POSITION_WORLD - wp;
	float dist = length(to);
	float steep = abs(to.y) / max(dist, 0.01);
	vec2 p = floor(wp.xz * 24.0) / 24.0;
	float w = sin(p.x * 5.0 + t * 0.7 + sin(p.y * 3.0 + t * 0.4) * 1.6) + sin(p.y * 6.3 - t * 0.6 + sin(p.x * 2.2) * 1.9);
	float line = smoothstep(1.72, 1.95, w);
	float ring = 0.0;
	for (int i = 0; i < 8; i++) {
		float r = rings[i].z * 1.5;
		float g = abs(distance(p, rings[i].xy) - r);
		float g2 = abs(distance(p, rings[i].xy) - r * 0.6);
		ring += rings[i].w * (smoothstep(0.10, 0.0, g) + 0.6 * smoothstep(0.08, 0.0, g2));
	}
	vec3 d = lamp_pos - wp;
	float len = max(length(d), 0.05);
	float spot = smoothstep(0.78, 0.965, dot(-d / len, lamp_dir)) + 0.08;
	float lit = 0.06 + COLOR.r * 0.5 + COLOR.g * power * 0.6 + lamp_on * spot / (1.0 + len * len * 0.05);
	lit *= exp(-dist * 0.03);
	vec3 c = vec3(0.022, 0.085, 0.092) * lit + vec3(0.45, 0.7, 0.62) * (line * 0.22 + ring) * (lit + 0.05);
	ALBEDO = c;
	ALPHA = clamp(mix(0.18, 0.36, steep) + line * 0.15 + ring * 0.5, 0.0, 0.9);
}
