"""Shared scene validation and native PowerPoint object properties."""
from __future__ import annotations

import math
import re

from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement


META = set('type id name opacity group rotation'.split())
BOX = set('x y w h'.split())
STYLE = set('fill line line_width'.split())
LABEL = set('label font_size'.split())
ARROW = set('x1 y1 x2 y2 line line_width arrowhead start_arrowhead end_arrowhead arrow_width arrow_length'.split())
BASIC = set('rect round_rect ellipse triangle diamond hexagon chevron cylinder cloud star droplet'.split())
FIELDS = {kind: BOX | STYLE for kind in BASIC}
FIELDS.update({
    'text': BOX | set('text font_size font bold italic align valign color word_wrap margin space_after'.split()),
    'polygon': STYLE | {'points'},
    'line': ARROW, 'arrow': ARROW,
    'particle_cluster': BOX | STYLE | LABEL | {'count', 'diameter'},
    'layered_block': BOX | {'layers', 'line', 'line_width', 'font_size'},
    'cell': BOX | STYLE | LABEL | set('nucleus_fill nucleus_line particles particle_fill particle_line'.split()),
    'membrane': BOX | set('spacing head tail head_fill line tail_line'.split()),
    'beaker': BOX | STYLE | LABEL | {'liquid_fill', 'liquid_fraction'},
    'uv_lamp': BOX | STYLE | {'highlight'},
    'fan': BOX | STYLE | LABEL | set('blade_fill hub_fill blades text_color font'.split()),
    'petri_dish': BOX | STYLE | LABEL | {'inner_fill', 'bold', 'font'},
    'material_block': BOX | LABEL | set('depth skew top_fill front_fill side_fill line grain_lines grain_line bold font'.split()),
    'dimension_arrow': ARROW | LABEL | {'text_color'},
    'control_panel': BOX | STYLE | {'displays', 'indicators', 'display_font_size'},
    'group': {'objects'},
})
NUMBERS = set('x y w h x1 y1 x2 y2 opacity rotation line_width font_size margin space_after count diameter particles spacing head tail liquid_fraction depth skew grain_lines blades display_font_size'.split())
POSITIVE = set('w h font_size diameter spacing head tail display_font_size'.split())
COUNTS = {'count', 'particles', 'grain_lines', 'blades'}


def number(value, path):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{path}: expected a finite number')
    return float(value)


def check_color(value, path):
    if value is not None and (not isinstance(value, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', value)):
        raise ValueError(f'{path}: expected #RRGGBB or null')


def unknown_fields(obj, allowed, path):
    unknown = sorted(k for k in obj if k not in allowed and not k.startswith('_'))
    if unknown:
        raise ValueError(f'{path}: unsupported field(s): {", ".join(unknown)}')


def validate_object(obj, path='object', ids=None):
    ids = set() if ids is None else ids
    if not isinstance(obj, dict):
        raise ValueError(f'{path}: expected an object')
    kind = obj.get('type')
    if not isinstance(kind, str) or kind not in FIELDS:
        raise ValueError(f'{path}.type: unsupported object type {kind!r}')
    unknown_fields(obj, FIELDS[kind] | META, path)
    for key in ('id', 'name'):
        if key in obj and (not isinstance(obj[key], str) or not obj[key].strip()):
            raise ValueError(f'{path}.{key}: expected a nonempty string')
    if 'id' in obj:
        if obj['id'] in ids:
            raise ValueError(f'{path}.id: duplicate id {obj["id"]!r}')
        ids.add(obj['id'])
    for key, value in obj.items():
        if key in NUMBERS:
            n = number(value, f'{path}.{key}')
            if key in POSITIVE and n <= 0:
                raise ValueError(f'{path}.{key}: must be positive')
            if key in COUNTS and (n < 0 or n != int(n)):
                raise ValueError(f'{path}.{key}: expected a nonnegative integer')
            if key in {'line_width', 'margin', 'space_after', 'depth', 'skew'} and n < 0:
                raise ValueError(f'{path}.{key}: must be nonnegative')
            if key in {'opacity', 'liquid_fraction'} and not 0 <= n <= 1:
                raise ValueError(f'{path}.{key}: must be between 0 and 1')
        if key in {'fill', 'line', 'color', 'text_color', 'highlight', 'grain_line', 'tail_line'} or key.endswith(('_fill', '_line')):
            check_color(value, f'{path}.{key}')
    for key in ('bold', 'italic', 'word_wrap', 'group'):
        if key in obj and not isinstance(obj[key], bool):
            raise ValueError(f'{path}.{key}: expected true or false')
    for key, allowed in {'align': {'left', 'center', 'right'}, 'valign': {'top', 'middle', 'bottom'},
                         'arrow_width': {'sm', 'med', 'lg'}, 'arrow_length': {'sm', 'med', 'lg'},
                         'arrowhead': {'none', 'triangle', 'stealth', 'diamond', 'oval', 'arrow'},
                         'start_arrowhead': {'none', 'triangle', 'stealth', 'diamond', 'oval', 'arrow'},
                         'end_arrowhead': {'none', 'triangle', 'stealth', 'diamond', 'oval', 'arrow'}}.items():
        if key in obj and obj[key] not in allowed:
            raise ValueError(f'{path}.{key}: expected one of {sorted(allowed)}')
    if kind == 'group':
        children = obj.get('objects')
        if not isinstance(children, list) or not children:
            raise ValueError(f'{path}.objects: expected a nonempty array')
        for i, child in enumerate(children):
            validate_object(child, f'{path}.objects[{i}]', ids)
        return
    required = {'x1', 'y1', 'x2', 'y2'} if kind in {'line', 'arrow', 'dimension_arrow'} else BOX
    if kind == 'membrane':
        required = {'x', 'y', 'w'}
    if kind == 'polygon':
        points = obj.get('points')
        if not isinstance(points, list) or len(points) < 3:
            raise ValueError(f'{path}.points: expected at least three [x,y] points')
        for point in points:
            if not isinstance(point, (list, tuple)) or len(point) != 2:
                raise ValueError(f'{path}.points: expected [x,y] points')
            for coordinate in point:
                number(coordinate, f'{path}.points')
        required = set()
    missing = required - obj.keys()
    if missing:
        raise ValueError(f'{path}: missing {", ".join(sorted(missing))}')
    if kind == 'layered_block' and 'layers' in obj:
        if not isinstance(obj['layers'], list):
            raise ValueError(f'{path}.layers: expected an array')
        for i, layer in enumerate(obj['layers']):
            loc = f'{path}.layers[{i}]'
            if not isinstance(layer, dict):
                raise ValueError(f'{loc}: expected an object')
            unknown_fields(layer, STYLE | {'ratio', 'label', 'font_size', 'text_color'}, loc)
            for key in ('ratio', 'font_size'):
                if key in layer and number(layer[key], f'{loc}.{key}') <= 0:
                    raise ValueError(f'{loc}.{key}: must be positive')
            for key in ('fill', 'line', 'text_color'):
                if key in layer:
                    check_color(layer[key], f'{loc}.{key}')
    for key in ('displays', 'indicators'):
        if key in obj and (not isinstance(obj[key], list) or not all(isinstance(v, str) for v in obj[key])):
            raise ValueError(f'{path}.{key}: expected an array of strings')
    for value in obj.get('indicators', []):
        check_color(value, f'{path}.indicators')


def validate_scene(scene):
    if not isinstance(scene, dict):
        raise ValueError('Scene must be a JSON object')
    unknown_fields(scene, {'slide', 'background', 'objects'}, 'scene')
    if not isinstance(scene.get('objects'), list) or not scene['objects']:
        raise ValueError('scene.objects: expected a nonempty array')
    cfg = scene.get('slide', {})
    if not isinstance(cfg, dict):
        raise ValueError('scene.slide: expected an object')
    unknown_fields(cfg, {'width', 'height'}, 'scene.slide')
    for key, value in cfg.items():
        if number(value, f'scene.slide.{key}') <= 0:
            raise ValueError(f'scene.slide.{key}: must be positive')
    if 'background' in scene:
        check_color(scene['background'], 'scene.background')
        if scene['background'] is None:
            raise ValueError('scene.background: must be #RRGGBB')
    ids = set()
    for i, obj in enumerate(scene['objects']):
        validate_object(obj, f'objects[{i}]', ids)


def strip_theme_style(shape):
    style = shape._element.find(qn('p:style'))
    if style is not None:
        shape._element.remove(style)
    if hasattr(shape, 'shadow'):
        shape.shadow.inherit = False


def apply_opacity(shape, opacity):
    """Multiply explicit fill, line and text alpha, preserving child opacity."""
    if opacity == 1:
        return
    for color in shape._element.xpath('.//a:srgbClr | .//a:schemeClr'):
        alpha = color.find(qn('a:alpha'))
        previous = int(alpha.get('val')) if alpha is not None else 100000
        if alpha is None:
            alpha = OxmlElement('a:alpha')
            color.append(alpha)
        alpha.set('val', str(round(previous * opacity)))


def finish_object(parent, obj, shapes):
    if not shapes:
        return None
    # Compound rotation must rotate the complete object, including its offsets.
    if len(shapes) > 1 and (obj.get('group') or obj.get('rotation', 0)):
        shapes = [parent.shapes.add_group_shape(shapes)]
        shapes[0].rotation = float(obj.get('rotation', 0))
    title = obj.get('name', obj.get('id'))
    for i, shape in enumerate(shapes):
        strip_theme_style(shape)
        if title:
            shape.name = title if len(shapes) == 1 else f'{title}/{i + 1}'
        if obj.get('id'):
            props = shape._element.xpath('./p:nvSpPr/p:cNvPr | ./p:nvCxnSpPr/p:cNvPr | ./p:nvGrpSpPr/p:cNvPr')
            if props:
                props[0].set('descr', 'sci-ppt:' + obj['id'])
        apply_opacity(shape, float(obj.get('opacity', 1)))
    return shapes[0] if len(shapes) == 1 else shapes
