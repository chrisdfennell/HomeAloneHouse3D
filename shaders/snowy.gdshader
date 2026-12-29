shader_type spatial;
render_mode cull_disabled;
// Snow that has settled on whatever faces up: bark, needles.
uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 color : source_color = vec3(1.0);
uniform vec3 uv_scale = vec3(1.0);
uniform vec3 uv_offset = vec3(0.0);
uniform float cut = 0.0;             // needles: where the picture is cut out
uniform float snow = 1.0;
uniform float from = 0.35;           // how steep it may be and still hold snow
varying vec3 up_n;
varying vec3 world;

void vertex() {
	UV = UV * uv_scale.xy + uv_offset.xy;
	up_n = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float bump(vec3 p) { return sin(p.x * 9.1 + sin(p.z * 5.3)) * sin(p.z * 8.3 + p.y * 4.7) * 0.5 + sin(p.x * 23.0 + p.y * 17.0) * sin(p.z * 27.0) * 0.25; }

void fragment() {
	vec4 t = texture(color_map, UV);
	vec4 a = texture(arm_map, UV);
	vec3 n = normalize(up_n) * (cut > 0.0 ? sign(up_n.y + 0.0001) : 1.0);
	float s = smoothstep(from, from + 0.30, n.y + 0.22 * bump(world)) * snow;
	if (cut <= 0.0) t.rgb = mix(t.rgb, vec3(dot(t.rgb, vec3(0.3, 0.6, 0.1))) * vec3(1.06, 1.0, 0.92), 0.78);      // the picture is a red pine's
	ALBEDO = mix(t.rgb * color, vec3(0.80, 0.83, 0.88), s);
	NORMAL_MAP = mix(texture(normal_map, UV).rgb, vec3(0.5, 0.5, 1.0), s * 0.8);
	NORMAL_MAP_DEPTH = cut > 0.0 ? 1.0 : 2.2;
	AO = a.r;
	ROUGHNESS = mix(a.g, 0.75, s);
	SPECULAR = 0.25;
#ifdef NEEDLES
	ALPHA = smoothstep(0.012, 0.05, max(t.r, max(t.g, t.b)));      // the picture's ground is black
	ALPHA_SCISSOR_THRESHOLD = cut;
#endif
}
