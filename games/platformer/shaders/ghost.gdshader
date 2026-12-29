// A toy block that is fast asleep: pale, see-through, breathing slowly.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, shadows_disabled;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 1.6);
	float breathe = 0.5 + 0.5 * sin(TIME * 1.6);
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	EMISSION = ALBEDO * (0.35 + 0.25 * breathe + UV.y);
	ALPHA = clamp(0.26 + 0.08 * breathe + rim * 0.5 + UV.y * 0.6, 0.0, 0.95);
}
