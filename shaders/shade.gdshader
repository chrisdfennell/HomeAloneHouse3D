shader_type spatial;
render_mode cull_disabled;
// Linen around a bulb: every thread lets through as much light as reaches it, so there is a warm spot where the bulb hangs.
uniform sampler2D cloth : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cloth_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 color : source_color = vec3(1.0);
uniform vec3 warm = vec3(1.0, 0.69, 0.39);
uniform float bulb = 1.405;      // height of the bulb over the foot of the lamp
uniform float power = 0.046;
varying vec3 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec3 t = texture(cloth, UV).rgb;
	float l = dot(t, vec3(0.333));
	vec2 r = at.xz;
	vec3 to = vec3(r.x, at.y - bulb, r.y);
	float d2 = dot(to, to);
	float cosine = length(r) / sqrt(d2);
	float slub = 0.55 + 0.9 * smoothstep(0.35, 0.85, l);
	ALBEDO = t * color;
	NORMAL_MAP = texture(cloth_n, UV).rgb;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
	float inside = FRONT_FACING ? 1.0 : 1.7;
	EMISSION = warm * power * cosine / d2 * slub * inside;
}
