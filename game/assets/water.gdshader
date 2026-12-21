shader_type spatial;
uniform float tide = 0.;
void fragment(){
	vec2 p = UV*vec2(25.,22.);
	float t = TIME*(.9+tide*2.);
	float a = sin(p.x*2.+p.y*4.+t)+cos(p.x*3.-t)*sin(p.y*6.+t);
	float b = sin(8.*p.x+a)*cos(p.y*12.+t);
	NORMAL_MAP = vec3(.5+.037*a,.5+.055*b,.98);
	ALBEDO = vec3(.056,.135,.14)+a*.008;
	ROUGHNESS = .19+.06*b;
	METALLIC = .46;
}
