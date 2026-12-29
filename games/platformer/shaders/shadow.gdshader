// The landing marker: a soft dark blot with a thin light ring, so it reads on snow and on dark wood.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;
uniform float strength = 0.7;
uniform float ring = 0.0;
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float blot = (1.0 - smoothstep(0.25, 0.85, d)) * strength;
	float line = (1.0 - smoothstep(0.02, 0.06, abs(d - 0.88))) * ring;
	ALBEDO = mix(vec3(0.004, 0.006, 0.02), vec3(1.0, 0.72, 0.25), line);
	ALPHA = max(blot, line);
}
