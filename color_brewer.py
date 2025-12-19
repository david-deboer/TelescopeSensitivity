import json
from copy import copy


def get_scheme_info(colors):
    schemes = {}
    str_of_int = [str(k) for k in range(20)]
    for sn, clr in colors.items():
        if sn == 'Reference':
            continue
        n = max([int(k) for k in clr.keys() if k in str_of_int])
        schemes[sn] = n
    return schemes


def colors(scheme_name, number_of_colors):
    """Load a Color Brewer color scheme from a JSON file.

    Args:
        scheme_name (str): The name of the color scheme to load.
        number_of_colors (int): The number of colors to retrieve from the scheme.
    Returns:
        list: A list of color hex strings.
    """
    with open('color_brewer.json', 'r') as f:
        colors = json.load(f)

    color_list = []
    try:
        colors2use = colors[scheme_name][str(number_of_colors)]
    except KeyError:
        schemes = get_scheme_info(colors)
        if schemes[scheme_name] >= number_of_colors:
            colors2use = colors[scheme_name][str(schemes[scheme_name])]
        else:
            for another_scheme, n_colors in schemes.items():
                if another_scheme == scheme_name:
                    continue
                if n_colors + schemes[scheme_name] >= number_of_colors:
                    break
            else:
                raise ValueError(f"Cannot find a combination of 2 schemes to reach {number_of_colors} colors.")
            print(f"Adding colors to {scheme_name} from {another_scheme} to reach {number_of_colors} colors.")
            colors2use = colors[scheme_name][str(schemes[scheme_name])]
            colors2use += colors[another_scheme][str(schemes[another_scheme])]

    for rgb_str in colors2use:
        rgb = tuple(map(int, rgb_str.split("(")[1].strip(')').split(',')))
        hex_color = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
        color_list.append(hex_color)
    return color_list