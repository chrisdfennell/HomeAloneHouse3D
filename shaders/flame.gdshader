shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
instance uniform float seed = 0.0;

float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(normalize(cross(vec3(0, 1, 0), INV_VIEW_MATRIX[2].xyz)), 0), vec4(0, 1, 0, 0), vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0, 1, 0))), 0), MODEL_MATRIX[3]);
}

void fragment() {
	vec2 uv = vec2(UV.x - 0.5, 1.0 - UV.y);
	float t = TIME * 1.1 + seed * 13.0;
	uv.x += (n(vec2(uv.y * 3.0 + seed, t * 1.3)) - 0.5) * 0.35 * uv.y;
	float body = 1.0 - smoothstep(0.0, 1.0, abs(uv.x) * 2.6 / (1.02 - uv.y * 0.85));
	float f = body * (n(vec2(uv.x * 7.0 + seed, uv.y * 3.0 - t * 2.0)) * 0.7 + 0.55) - uv.y * 0.75;
	f = clamp(f * 1.7, 0.0, 1.0) * smoothstep(0.0, 0.06, uv.y);
	ALBEDO = mix(vec3(0.9, 0.12, 0.01), vec3(1.0, 0.50, 0.12), f) * 0.75;
	ALPHA = f * 0.85;
}
