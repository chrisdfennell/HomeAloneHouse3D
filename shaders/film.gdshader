shader_type canvas_item;
// What a real camera adds: a breath of grain and slightly darker corners.
uniform float grain = 0.035;

float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }

void fragment() {
	float seed = floor(mod(TIME, 16.0) * 24.0);
	float n = h(FRAGCOORD.xy + seed * 17.0) + h(FRAGCOORD.xy * 0.5 + seed * 31.0) - 1.0;
	vec2 c = SCREEN_UV - 0.5;
	float v = 0.30 * smoothstep(0.10, 0.55, dot(c, c));
	float a = grain * abs(n) + v * (1.0 - grain * abs(n));
	COLOR = vec4(vec3(n > 0.0 ? grain * n / max(a, 0.0001) : 0.0), a);
}
