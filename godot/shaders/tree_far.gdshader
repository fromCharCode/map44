shader_type spatial;
// Fernbäume: ein Viereck je Baum mit Ansichten des vollen Modells aus 8 x 8 Richtungen der oberen Halbkugel
// (veg_impostor.gd). Farbe, Normale, Himmelssicht und Tiefe stammen aus dem Nahmodell und laufen durch dasselbe
// Blattlicht, deshalb passen Helligkeit und Umriss beim Wechsel. Zwischen Nachbaransichten entscheidet ein Punktmuster.
render_mode cull_disabled;

#include "res://shaders/tree_far.gdshaderinc"
