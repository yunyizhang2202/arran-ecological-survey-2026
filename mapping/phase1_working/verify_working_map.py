"""Verify the local Phase 1 evidence package after relocation."""
from pathlib import Path
import tempfile
import shutil
import json
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from qgis.core import QgsApplication, QgsProject, QgsLayoutItemMap

ROOT = Path(__file__).resolve().parent
app = QgsApplication([], False)
app.initQgis()
with tempfile.TemporaryDirectory(prefix='arran_phase1_verify_') as temporary:
    moved = Path(temporary) / 'mapping'
    shutil.copytree(ROOT.parent, moved)
    project = QgsProject.instance()
    assert project.read(str(moved / 'phase1_working/Arran_Phase1_Working.qgz'))
    invalid = [layer.name() for layer in project.mapLayers().values() if not layer.isValid()]
    assert not invalid, invalid
    original_paths = [layer.name() for layer in project.mapLayers().values() if str(ROOT.parent) in layer.source()]
    assert not original_paths, original_paths
    notes = project.mapLayersByName('Target notes')[0]
    assert notes.featureCount() == 48
    assert project.mapLayersByName('Bog Phase 1 field sites (7)')[0].featureCount() == 7
    assert project.mapLayersByName('Bog habitat context only - no Phase 1 plant survey (2)')[0].featureCount() == 2
    layouts = [layout.name() for layout in project.layoutManager().layouts()]
    assert len(layouts) == 2
    imagery = project.mapLayersByName('Sentinel-2 2026-09-11 - RGB 10 m')
    imagery_covers_maps = None
    if imagery:
        imagery_covers_maps = all(imagery[0].extent().contains(item.extent())
                                  for layout in project.layoutManager().layouts()
                                  for item in layout.items() if isinstance(item, QgsLayoutItemMap))
        assert imagery_covers_maps, 'Map layout extends beyond the downloaded image context'
    checks = {'all_layers_valid_after_relocation': True, 'no_original_absolute_source_paths': True,
              'habitat_polygon_features': project.mapLayersByName('Habitat polygons - editable')[0].featureCount(),
              'note_positions': notes.featureCount(), 'layouts': layouts,
              'primary_imagery_covers_complete_map_frames': imagery_covers_maps}
    (ROOT / 'portability_checks.json').write_text(json.dumps(checks, indent=2) + '\n')
    print(json.dumps(checks, indent=2))
