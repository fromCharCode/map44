@tool
extends EditorPlugin

const Ausfuhr := preload("res://addons/geruest/ausfuhr.gd")
var _ausfuhr: EditorExportPlugin


func _enter_tree() -> void:
	_ausfuhr = Ausfuhr.new()
	add_export_plugin(_ausfuhr)


func _exit_tree() -> void:
	remove_export_plugin(_ausfuhr)
