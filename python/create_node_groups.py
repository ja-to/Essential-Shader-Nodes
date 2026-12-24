# SPDX-License-Identifier: GPL-3.0-or-later
import bpy


VERSION = [0,1,0]


def _create_node_group(group_name, recreate=False):
    node_group = bpy.data.node_groups.get(group_name)

    if node_group and not recreate:
        return node_group

    if node_group and recreate:
        node_group.nodes.clear()
    else:
        node_group = bpy.data.node_groups.new(group_name, 'ShaderNodeTree')

    node_group["version"] = VERSION

    return node_group


def create_signed_normal_z_group(recreate=False):
    group_name = "Create Signed Normal Z"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "VECTOR"
    node_group.description = "Creates the Z-component (blue-channel) of a signed normal map based on the X and Y components."

    interface = node_group.interface

    in_vector = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'INPUT'), None)
    if not in_vector:
        in_vector = node_group.interface.new_socket("Signed Normal", in_out='INPUT', socket_type='NodeSocketVector')
    in_vector.default_value = (0.0, 0.0, 1.0)
    in_vector.hide_value = True

    out_normal = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'OUTPUT'), None)
    if not out_normal:
        out_normal = node_group.interface.new_socket("Signed Normal", in_out='OUTPUT', socket_type='NodeSocketVector')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-1000, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (850, 0)

    multiply_add = nodes.new('ShaderNodeVectorMath')
    multiply_add.operation = 'MULTIPLY_ADD'
    multiply_add.location = (-700, 0)
    multiply_add.inputs[1].default_value = (1.0, 1.0, 0.0)
    multiply_add.inputs[2].default_value = (0.0, 0.0, 0.0)

    separate_xyz = nodes.new('ShaderNodeSeparateXYZ')
    separate_xyz.location = (-350, 150)

    dot_product = nodes.new('ShaderNodeVectorMath')
    dot_product.operation = 'DOT_PRODUCT'
    dot_product.location = (-350, -150)

    subtract = nodes.new('ShaderNodeMath')
    subtract.operation = 'SUBTRACT'
    subtract.location = (-100, -150)
    subtract.inputs[0].default_value = 1.0

    sqrt_node = nodes.new('ShaderNodeMath')
    sqrt_node.operation = 'SQRT'
    sqrt_node.location = (150, -150)

    combine_xyz = nodes.new('ShaderNodeCombineXYZ')
    combine_xyz.location = (450, 0)


    links.new(group_input.outputs['Signed Normal'], multiply_add.inputs['Vector'])

    links.new(multiply_add.outputs['Vector'], separate_xyz.inputs['Vector'])
    links.new(multiply_add.outputs['Vector'], dot_product.inputs[0])
    links.new(multiply_add.outputs['Vector'], dot_product.inputs[1])

    links.new(dot_product.outputs['Value'], subtract.inputs[1])
    links.new(subtract.outputs['Value'], sqrt_node.inputs['Value'])

    links.new(separate_xyz.outputs['X'], combine_xyz.inputs['X'])
    links.new(separate_xyz.outputs['Y'], combine_xyz.inputs['Y'])
    links.new(sqrt_node.outputs['Value'], combine_xyz.inputs['Z'])

    links.new(combine_xyz.outputs['Vector'], group_output.inputs['Signed Normal'])

    return node_group


def create_normal_map_signed_group(recreate=False):
    group_name = "Normal Map Signed"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "VECTOR"
    node_group.description = "Generate a tangent-space normal map from a signed normal."

    interface = node_group.interface

    in_menu = next((item for item in interface.items_tree if item.name == "Menu" and item.in_out == 'INPUT'), None)
    if not in_menu:
        in_menu = node_group.interface.new_socket("Menu", in_out='INPUT', socket_type='NodeSocketMenu')
    node_group.interface.items_tree[0].optional_label = True

    in_vector = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'INPUT'), None)
    if not in_vector:
        in_vector = node_group.interface.new_socket("Signed Normal", in_out='INPUT', socket_type='NodeSocketVector')
    in_vector.default_value = (0.0, 0.0, 1.0)
    in_vector.hide_value = True

    in_strength = next((item for item in interface.items_tree if item.name == "Strength" and item.in_out == 'INPUT'), None)
    if not in_strength:
        in_strength = node_group.interface.new_socket("Strength", in_out='INPUT', socket_type='NodeSocketFloat')
    in_strength.default_value = 1.0

    out_normal = next((item for item in interface.items_tree if item.name == "Normal" and item.in_out == 'OUTPUT'), None)
    if not out_normal:
        out_normal = node_group.interface.new_socket("Normal", in_out='OUTPUT', socket_type='NodeSocketVector')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-1500, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (950, 0)

    geom_node = nodes.new('ShaderNodeNewGeometry')
    geom_node.location = (-650, 250)
    for socket in geom_node.outputs:
        if socket.name != "Normal":
            socket.hide = True

    tangent_node = nodes.new('ShaderNodeTangent')
    tangent_node.location = (-650, 150)
    tangent_node.direction_type = 'UV_MAP'

    menu_switch = nodes.new('GeometryNodeMenuSwitch')
    menu_switch.location = (-650, 0)
    menu_switch.data_type = 'VECTOR'
    menu_switch.enum_definition.enum_items[0].name = "OpenGL"
    menu_switch.enum_definition.enum_items[1].name = "DirectX"
    # Need to coerce socket then set default value after
    links.new(group_input.outputs['Menu'], menu_switch.inputs[0])
    in_menu.default_value = 'DirectX'

    scale_in = nodes.new('ShaderNodeVectorMath')
    scale_in.operation = 'SCALE'
    scale_in.location = (-1250, -100)
    scale_in.inputs['Scale'].default_value = 1.0

    normal_z = nodes.new('ShaderNodeGroup')
    normal_z.node_tree = create_signed_normal_z_group()
    normal_z.location = (-1050, -100)
    normal_z.width = 160
    normal_z.show_options = False

    vector_const = nodes.new('ShaderNodeVectorMath')
    vector_const.operation = 'MULTIPLY'
    vector_const.location = (-850, -200)
    vector_const.inputs[1].default_value = (1.000, -1.000, 1.000)

    sep_xyz = nodes.new('ShaderNodeSeparateXYZ')
    sep_xyz.location = (-400, 0)

    cross_node = nodes.new('ShaderNodeVectorMath')
    cross_node.operation = 'CROSS_PRODUCT'
    cross_node.location = (-400, 300)
    cross_node.label = "Bitangent"

    scale_1 = nodes.new('ShaderNodeVectorMath')
    scale_1.operation = 'SCALE'
    scale_1.location = (-100, 200)

    scale_2 = nodes.new('ShaderNodeVectorMath')
    scale_2.operation = 'SCALE'
    scale_2.location = (-100, 0)

    scale_3 = nodes.new('ShaderNodeVectorMath')
    scale_3.operation = 'SCALE'
    scale_3.location = (-100, -200)

    add_1 = nodes.new('ShaderNodeVectorMath')
    add_1.operation = 'ADD'
    add_1.location = (250, 0)

    add_2 = nodes.new('ShaderNodeVectorMath')
    add_2.operation = 'ADD'
    add_2.location = (450, 0)

    normalize_node = nodes.new('ShaderNodeVectorMath')
    normalize_node.operation = 'NORMALIZE'
    normalize_node.location = (650, 0)


    links.new(group_input.outputs['Signed Normal'], scale_in.inputs['Vector'])
    links.new(group_input.outputs['Strength'], scale_in.inputs['Scale'])

    links.new(scale_in.outputs['Vector'], normal_z.inputs['Signed Normal'])

    links.new(normal_z.outputs['Signed Normal'], menu_switch.inputs[1])
    links.new(normal_z.outputs['Signed Normal'], vector_const.inputs[0])

    links.new(vector_const.outputs['Vector'], menu_switch.inputs[2])
    links.new(menu_switch.outputs[0], sep_xyz.inputs[0])

    links.new(geom_node.outputs['Normal'], cross_node.inputs[0])
    links.new(tangent_node.outputs['Tangent'], cross_node.inputs[1])

    links.new(tangent_node.outputs['Tangent'], scale_1.inputs['Vector'])
    links.new(sep_xyz.outputs['X'], scale_1.inputs['Scale'])

    links.new(cross_node.outputs['Vector'], scale_2.inputs['Vector'])
    links.new(sep_xyz.outputs['Y'], scale_2.inputs['Scale'])

    links.new(geom_node.outputs['Normal'], scale_3.inputs['Vector'])
    links.new(sep_xyz.outputs['Z'], scale_3.inputs['Scale'])

    links.new(scale_1.outputs['Vector'], add_1.inputs[0])
    links.new(scale_2.outputs['Vector'], add_1.inputs[1])

    links.new(add_1.outputs['Vector'], add_2.inputs[0])
    links.new(scale_3.outputs['Vector'], add_2.inputs[1])

    links.new(add_2.outputs['Vector'], normalize_node.inputs[0])
    links.new(normalize_node.outputs['Vector'], group_output.inputs['Normal'])

    return node_group


def create_signed_normal_to_color_group(recreate=False):
    group_name = "Signed Normal to Color"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "CONVERTER"
    node_group.description = "Converts a signed vector normal map to the color range of (0 to 1)"

    interface = node_group.interface

    in_normal = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'INPUT'), None)
    if not in_normal:
        in_normal = node_group.interface.new_socket("Signed Normal", in_out='INPUT', socket_type='NodeSocketVector')
    in_normal.default_value = (0, 0, 1.0)
    in_normal.hide_value = True

    out_color = next((item for item in interface.items_tree if item.name == "Color" and item.in_out == 'OUTPUT'), None)
    if not out_color:
        out_color = node_group.interface.new_socket("Color", in_out='OUTPUT', socket_type='NodeSocketColor')
    out_color.default_value = (0.5, 0.5, 1.0, 1.0)


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-400, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (400, 0)

    multiply_add = nodes.new('ShaderNodeVectorMath')
    multiply_add.operation = 'MULTIPLY_ADD'
    multiply_add.location = (0, 0)
    multiply_add.inputs[1].default_value = (0.5, 0.5, 0.5)
    multiply_add.inputs[2].default_value = (0.5, 0.5, 0.5)


    links.new(group_input.outputs['Signed Normal'], multiply_add.inputs['Vector'])
    links.new(multiply_add.outputs['Vector'], group_output.inputs['Color'])

    return node_group


def create_color_to_signed_normal_group(recreate=False):
    group_name = "Color to Signed Normal"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "CONVERTER"
    node_group.description = "Converts a normal map from color to a signed vector in the range of (-1 to +1)"

    interface = node_group.interface

    in_color = next((item for item in interface.items_tree if item.name == "Color" and item.in_out == 'INPUT'), None)
    if not in_color:
        in_color = node_group.interface.new_socket("Color", in_out='INPUT', socket_type='NodeSocketColor')
    in_color.default_value = (0.5, 0.5, 1.0, 1.0)
    in_color.hide_value = True

    out_normal = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'OUTPUT'), None)
    if not out_normal:
        out_normal = node_group.interface.new_socket("Signed Normal", in_out='OUTPUT', socket_type='NodeSocketVector')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-400, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (400, 0)

    multiply_add = nodes.new('ShaderNodeVectorMath')
    multiply_add.operation = 'MULTIPLY_ADD'
    multiply_add.location = (0, 0)
    multiply_add.inputs[1].default_value = (2.0, 2.0, 2.0)
    multiply_add.inputs[2].default_value = (-1.0, -1.0, -1.0)


    links.new(group_input.outputs['Color'], multiply_add.inputs['Vector'])
    links.new(multiply_add.outputs['Vector'], group_output.inputs['Signed Normal'])

    return node_group


def create_combine_normal_group(recreate=False):
    group_name = "Combine Normal"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "CONVERTER"
    node_group.description = """Combines a signed normal texture with an additional normal map.
    Exposes positive or negative strength values and an influence value which accepts a texture mask input."""

    interface = node_group.interface

    in_a = next((item for item in interface.items_tree if item.name == "A (Signed Normal)" and item.in_out == 'INPUT'), None)
    if not in_a:
        in_a = node_group.interface.new_socket("A (Signed Normal)", in_out='INPUT', socket_type='NodeSocketVector')
    in_a.default_value = (0.0, 0.0, 1.0)
    in_a.hide_value = True

    in_b_color = next((item for item in interface.items_tree if item.name == "B (Color)" and item.in_out == 'INPUT'), None)
    if not in_b_color:
        in_b_color = node_group.interface.new_socket("B (Color)", in_out='INPUT', socket_type='NodeSocketColor')
    in_b_color.default_value = (0.5, 0.5, 1.0, 1.0)
    in_b_color.hide_value = True

    in_b_strength = next((item for item in interface.items_tree if item.name == "B Strength" and item.in_out == 'INPUT'), None)
    if not in_b_strength:
        in_b_strength = node_group.interface.new_socket("B Strength", in_out='INPUT', socket_type='NodeSocketFloat')
    in_b_strength.default_value = 1.0

    in_b_influence = next((item for item in interface.items_tree if item.name == "B Influence" and item.in_out == 'INPUT'), None)
    if not in_b_influence:
        in_b_influence = node_group.interface.new_socket("B Influence", in_out='INPUT', socket_type='NodeSocketFloat')
    in_b_influence.default_value = 1.0
    in_b_influence.min_value = 0
    in_b_influence.max_value = 1
    in_b_influence.subtype = 'FACTOR'

    out_normal = next((item for item in interface.items_tree if item.name == "Signed Normal" and item.in_out == 'OUTPUT'), None)
    if not out_normal:
        out_normal = node_group.interface.new_socket("Signed Normal", in_out='OUTPUT', socket_type='NodeSocketVector')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-1000, 200)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (850, 300)

    multiply_add = nodes.new('ShaderNodeVectorMath')
    multiply_add.operation = 'MULTIPLY_ADD'
    multiply_add.location = (-500, -200)
    multiply_add.inputs[1].default_value = (2.0, 2.0, 0.0)
    multiply_add.inputs[2].default_value = (-1.0, -1.0, 0.0)

    scale_1 = nodes.new('ShaderNodeVectorMath')
    scale_1.operation = 'SCALE'
    scale_1.location = (-200, 0)

    scale_2 = nodes.new('ShaderNodeVectorMath')
    scale_2.operation = 'SCALE'
    scale_2.location = (100, 150)

    add_node = nodes.new('ShaderNodeVectorMath')
    add_node.operation = 'ADD'
    add_node.location = (450, 300)


    links.new(group_input.outputs['B (Color)'], multiply_add.inputs['Vector'])
    links.new(multiply_add.outputs['Vector'], scale_1.inputs['Vector'])
    links.new(group_input.outputs['B Strength'], scale_1.inputs['Scale'])

    links.new(scale_1.outputs['Vector'], scale_2.inputs['Vector'])
    links.new(group_input.outputs['B Influence'], scale_2.inputs['Scale'])

    links.new(group_input.outputs['A (Signed Normal)'], add_node.inputs[0])
    links.new(scale_2.outputs['Vector'], add_node.inputs[1])

    links.new(add_node.outputs['Vector'], group_output.inputs['Signed Normal'])

    return node_group


def create_normal_z_group(recreate=False):
    group_name = "Create Normal Z"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 160
    node_group.color_tag = "COLOR"
    node_group.description = "Creates the Z-component (blue-channel) of a normal map based on the X and Y components."

    interface = node_group.interface

    in_color = next((item for item in interface.items_tree if item.name == "Color" and item.in_out == 'INPUT'), None)
    if not in_color:
        in_color = node_group.interface.new_socket("Color", in_out='INPUT', socket_type='NodeSocketColor')
    in_color.default_value = (0.5, 0.5, 1.0, 1.0)
    in_color.hide_value = True

    out_color = next((item for item in interface.items_tree if item.name == "Color" and item.in_out == 'OUTPUT'), None)
    if not out_color:
        out_color = node_group.interface.new_socket("Color", in_out='OUTPUT', socket_type='NodeSocketColor')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-750, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (750, 0)

    node_1 = nodes.new('ShaderNodeGroup')
    node_1.node_tree = create_color_to_signed_normal_group()
    node_1.location = (-400, 0)

    node_2 = nodes.new('ShaderNodeGroup')
    node_2.node_tree = create_signed_normal_z_group()
    node_2.location = (-50, 0)

    node_3 = nodes.new('ShaderNodeGroup')
    node_3.node_tree = create_signed_normal_to_color_group()
    node_3.location = (350, 0)


    links.new(group_input.outputs['Color'], node_1.inputs['Color'])
    links.new(node_1.outputs['Signed Normal'], node_2.inputs['Signed Normal'])
    links.new(node_2.outputs['Signed Normal'], node_3.inputs['Signed Normal'])
    links.new(node_3.outputs['Color'], group_output.inputs['Color'])

    return node_group


def create_uv_mapping_group(recreate=False):
    group_name = "UV Mapping"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    node_group.default_group_node_width = 140
    node_group.color_tag = "VECTOR"
    node_group.description = "Compacts a UV texture-coordinate node setup allowing scale, translation, and rotation."

    interface = node_group.interface

    in_scale = next((item for item in interface.items_tree if item.name == "Scale" and item.in_out == 'INPUT'), None)
    if not in_scale:
        in_scale = node_group.interface.new_socket("Scale", in_out='INPUT', socket_type='NodeSocketVector')
        in_scale.default_value = (1.0, 1.0, 1.0)
        in_scale.dimensions = 2
    else:
        in_scale.default_value = (1.0, 1.0)
        in_scale.dimensions = 2

    in_location = next((item for item in interface.items_tree if item.name == "Location" and item.in_out == 'INPUT'), None)
    if not in_location:
        in_location = node_group.interface.new_socket("Location", in_out='INPUT', socket_type='NodeSocketVector')
        in_location.default_value = (0, 0, 0)
        in_location.dimensions = 2
    else:
        in_location.default_value = (0.0, 0.0)
        in_location.dimensions = 2


    in_rotation = next((item for item in interface.items_tree if item.name == "Rotation" and item.in_out == 'INPUT'), None)
    if not in_rotation:
        in_rotation = node_group.interface.new_socket("Rotation", in_out='INPUT', socket_type='NodeSocketFloat')
    in_rotation.default_value = 0.0

    out_vector = next((item for item in interface.items_tree if item.name == "Vector" and item.in_out == 'OUTPUT'), None)
    if not out_vector:
        out_vector = node_group.interface.new_socket("Vector", in_out='OUTPUT', socket_type='NodeSocketVector')


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-900, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (650, 200)

    tex_coord = nodes.new('ShaderNodeTexCoord')
    tex_coord.location = (-600, 300)

    combine_xyz = nodes.new('ShaderNodeCombineXYZ')
    combine_xyz.location = (-300, -100)
    combine_xyz.inputs['X'].default_value = 0.0
    combine_xyz.inputs['Y'].default_value = 0.0

    mapping = nodes.new('ShaderNodeMapping')
    mapping.vector_type = 'POINT'
    mapping.location = (300, 200)


    links.new(tex_coord.outputs['UV'], mapping.inputs['Vector'])
    links.new(group_input.outputs['Location'], mapping.inputs['Location'])
    links.new(combine_xyz.outputs['Vector'], mapping.inputs['Rotation'])
    links.new(group_input.outputs['Scale'], mapping.inputs['Scale'])
    links.new(group_input.outputs['Rotation'], combine_xyz.inputs['Z'])

    links.new(mapping.outputs['Vector'], group_output.inputs['Vector'])

    return node_group


def create_id_mask_group(recreate=False):
    group_name = "ID Mask"

    node_group = _create_node_group(group_name, recreate)

    if not recreate:
        return node_group

    nodes = node_group.nodes
    links = node_group.links

    tol = 0.05

    node_group.default_group_node_width = 140
    node_group.color_tag = "CONVERTER"
    node_group.description = """Create an ID mask by comparing a color input to a target color.
    Matched colors within a small tolerance create a white output which can be used as a mask."""

    interface = node_group.interface

    in_color = next((item for item in interface.items_tree if item.name == "Color" and item.in_out == 'INPUT'), None)
    if not in_color:
        in_color = node_group.interface.new_socket("Color", in_out='INPUT', socket_type='NodeSocketColor')
    in_color.default_value = (1.0, 1.0, 1.0, 1.0)
    in_color.hide_value = True

    in_target = next((item for item in interface.items_tree if item.name == "Target" and item.in_out == 'INPUT'), None)
    if not in_target:
        in_target = node_group.interface.new_socket("Target", in_out='INPUT', socket_type='NodeSocketColor')
    in_target.default_value = (1.0, 0.0, 0.0, 1.0)

    in_tolerance = next((item for item in interface.items_tree if item.name == "Tolerance" and item.in_out == 'INPUT'), None)
    if not in_tolerance:
        in_tolerance = node_group.interface.new_socket("Tolerance", in_out='INPUT', socket_type='NodeSocketFloat')
    in_tolerance.default_value = 0.5
    in_tolerance.subtype = 'FACTOR'
    in_tolerance.min_value = 0
    in_tolerance.max_value = 1

    out_color = next((item for item in interface.items_tree if item.name == "ID Mask" and item.in_out == 'OUTPUT'), None)
    if not out_color:
        out_color = node_group.interface.new_socket("ID Mask", in_out='OUTPUT', socket_type='NodeSocketFloat')
    out_color.default_value = 1.0


    group_input = nodes.new('NodeGroupInput')
    group_input.location = (-400, 0)
    
    group_output = nodes.new('NodeGroupOutput')
    group_output.location = (400, 0)

    distance = nodes.new('ShaderNodeVectorMath')
    distance.operation = 'DISTANCE'
    distance.location = (-150, 0)

    multiply = nodes.new('ShaderNodeMath')
    multiply.operation = 'MULTIPLY'
    multiply.location = (-150, -200)
    multiply.inputs[1].default_value = tol

    maximum = nodes.new('ShaderNodeMath')
    maximum.operation = 'MAXIMUM'
    maximum.inputs[1].default_value = 0.00001
    maximum.location = (-150, -400)

    map_range = nodes.new('ShaderNodeMapRange')
    map_range.location = (150, 0)
    map_range.inputs[3].default_value = 1.0
    map_range.inputs[4].default_value = 0

    links.new(group_input.outputs['Color'], distance.inputs[0])
    links.new(group_input.outputs['Target'], distance.inputs[1])
    links.new(group_input.outputs['Tolerance'], multiply.inputs[0])
    links.new(distance.outputs['Value'], map_range.inputs[0])
    links.new(multiply.outputs[0], maximum.inputs[0])
    links.new(maximum.outputs[0], map_range.inputs[2])
    links.new(map_range.outputs[0], group_output.inputs['ID Mask'])

    return node_group


create_id_mask_group(recreate=True)
create_signed_normal_z_group(recreate=True)
create_normal_map_signed_group(recreate=True)
create_signed_normal_to_color_group(recreate=True)
create_color_to_signed_normal_group(recreate=True)
create_combine_normal_group(recreate=True)
create_normal_z_group(recreate=True)
create_uv_mapping_group(recreate=True)
