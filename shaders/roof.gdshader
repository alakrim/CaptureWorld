shader_type sky;
// What lies beyond the walls under a roof: one flat colour. It stands in for the open sky so that nothing costly is painted
// there, and so that the engine keeps the very programs it uses out of doors (without any sky it would link a second set).
uniform vec4 shade : source_color = vec4(0.0, 0.0, 0.0, 1.0);
void sky() { COLOR = shade.rgb; }
