"""S44b: los archivos que se bajan de un volcán muestran lo mismo que la pantalla."""
import io

import numpy as np
import pytest
from PIL import Image, ImageDraw


def _abrir(png):
    return np.array(Image.open(io.BytesIO(png)).convert("RGB"))


@pytest.mark.parametrize("size", [6, 8, 12])
def test_el_borde_del_triangulo_no_entra_al_hueco(size):
    """Con halo y sin halo, el hueco del cráter tiene que medir lo mismo."""
    from dashboard.map_helpers import draw_volcano_marker_pil

    def hueco(halo):
        img = Image.new("RGB", (61, 61), (255, 255, 255))
        draw_volcano_marker_pil(ImageDraw.Draw(img), 30, 30, size=size, halo=halo)
        a = np.array(img)
        ImageDraw.floodfill(img, (30, 30), (255, 0, 0))
        return int((np.array(img) == (255, 0, 0)).all(-1).sum()), a
    con, a = hueco((15, 18, 24))
    sin, _ = hueco(None)
    assert con == sin > 0
    assert (a == (15, 18, 24)).all(-1).any(), "se perdió el borde oscuro"
