shader_type spatial;
// Schattenwurf der Fernbäume: Viereck zur Sonne mit der Tiefe des aufgenommenen Modells
render_mode cull_disabled;

#define SCHATTEN
#include "res://shaders/tree_far.gdshaderinc"
