"""Sprawdzenie prawdziwego okna Tk i eksportów również w zbudowanym EXE."""
import json
from pathlib import Path


def run(report_path: str) -> None:
    from gis_app import GisApp
    from dialogs import AnalysisDialog
    from layers import Feature, new_point_layer, save_point_layer, load_shapefile
    from pdf_export import export_map
    target = Path(report_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    app = GisApp()
    failures = []
    app.tk_root.report_callback_exception = lambda *args: failures.append(str(args[1]))
    try:
        for child in app.tk_root.winfo_children():
            child.destroy()
        app.open_main("test wydania")
        window = app.window
        app.tk_root.update()
        window.load_demo()
        app.tk_root.update()
        assert len(window.layers) == 2
        layer = window.active
        assert len(layer.features) == 236
        dialog = AnalysisDialog(window, layer)
        app.tk_root.update()
        before = [f.attrs['iop_analiza'] for f in layer.features]
        name = next(n for n, value in dialog.values.items() if value.get() != 0 and
                    len({f.attrs.get(n + '_norm') for f in layer.features}) > 1)
        dialog.values[name].set(-dialog.values[name].get())
        dialog.recompute()
        after = [f.attrs['iop_analiza'] for f in layer.features]
        assert before != after, 'Zmiana wagi musi zmienić wynik'
        dialog.close()
        window.set_theme('ciemny')
        app.tk_root.update()
        window.set_theme('jasny')
        app.tk_root.update()
        pdf = target.with_suffix('.pdf')
        export_map(pdf, window.map, title='PSIP — próba demonstracji IOP',
                   legend=[(l.name, l.legend()) for l in window.layers],
                   footer=['Zapis danych QA • H3 R7'], ground_m_per_px=window.map.m_per_px())
        assert pdf.read_bytes().startswith(b'%PDF-')
        points = new_point_layer('Punkty testowe')
        points.features.append(Feature(1, [[(500000.0, 470000.0)]], {'id': 1, 'nazwa': 'Punkt próbny'}))
        shp = target.with_suffix('.shp')
        save_point_layer(points, shp)
        assert len(load_shapefile(shp).features) == 1
        assert not failures, failures
        target.write_text(json.dumps({'ok': True, 'cells': len(layer.features),
                          'changed_weight': name, 'pdf_bytes': pdf.stat().st_size,
                          'points_roundtrip': 1, 'tk_callback_errors': failures}, indent=2), encoding='utf-8')
    except Exception as exc:
        target.write_text(json.dumps({'ok': False, 'error': str(exc), 'tk_callback_errors': failures}, indent=2), encoding='utf-8')
        raise
    finally:
        app.quit()
