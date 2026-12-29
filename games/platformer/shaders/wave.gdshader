// The ring that Bim sends out, seen as a thin shell. t runs from 0 to 1 once.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_back;
uniform float t = 1.0;
void fragment() {
	float edge = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.5);
	ALBEDO = vec3(1.0, 0.66, 0.24);
	ALPHA = edge * (1.0 - t) * 0.75;
}
