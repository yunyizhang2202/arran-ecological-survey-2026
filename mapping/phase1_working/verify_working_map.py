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
    candidate_count = project.mapLayersByName('Habitat polygons - editable')[0].featureCount()
    expected = {f'{site} Phase 1 working evidence' for site in ['North', 'South']}
    if candidate_count:
        expected.update(f'{site} provisional habitat boundaries' for site in ['North', 'South'])
    summer = project.mapLayersByName('Summer structural reference 2023-06-16 - GE01 source 0.46 m')
    if summer:
        expected.update(f'{site} high resolution interpretation' for site in ['North', 'South'])
        for site in ['North', 'South']:
            layout = project.layoutManager().layoutByName(f'{site} high resolution interpretation')
            assert summer[0].extent().contains(layout.itemById(f'{site}_habitat_main').extent())
    assert expected <= set(layouts), (expected, layouts)
    persisted_geometry_checks = None
    if candidate_count:
        candidates = list(project.mapLayersByName('Habitat polygons - editable')[0].getFeatures())
        assert all(f.geometry().isGeosValid() for f in candidates)
        assert all(f['verification_status'] == 'provisional imagery interpretation' for f in candidates)
        rest = {f['site']: f.geometry() for f in project.mapLayersByName('Boundaries not yet delineated')[0].getFeatures()}
        outlines = {f['site']: f.geometry() for f in project.mapLayersByName('Supplied plot boundaries')[0].getFeatures()}
        for site, plot in outlines.items():
            features = [f for f in candidates if f['site'] == site]
            assert abs(sum(f.geometry().area() for f in features) + rest[site].area() - plot.area()) < .01
            for i, feature in enumerate(features):
                assert feature.geometry().difference(plot).area() < .001
                for other in features[i + 1:]:
                    assert feature.geometry().intersection(other.geometry()).area() < .001
        persisted_geometry_checks = {'valid_geometries': True, 'nonoverlapping': True,
                                      'clipped_to_plots': True, 'remainder_reconciles': True,
                                      'field_verified_boundaries': 0}
    imagery = project.mapLayersByName('Sentinel-2 2026-09-11 - RGB 10 m')
    imagery_covers_maps = None
    if imagery:
        imagery_covers_maps = all(imagery[0].extent().contains(item.extent())
                                  for layout in project.layoutManager().layouts()
                                  for item in layout.items() if isinstance(item, QgsLayoutItemMap))
        assert imagery_covers_maps, 'Map layout extends beyond the downloaded image context'
    checks = {'all_layers_valid_after_relocation': True, 'no_original_absolute_source_paths': True,
              'habitat_polygon_features': candidate_count,
              'note_positions': notes.featureCount(), 'layouts': layouts,
              'primary_imagery_covers_complete_map_frames': imagery_covers_maps,
              'persisted_boundary_checks': persisted_geometry_checks}
    checks['summer_high_resolution_layers_valid'] = bool(summer) and summer[0].isValid()
    height = project.mapLayersByName('NLP 2025 surface minus terrain - structural proxy')
    checks['lidar_structural_layer_valid'] = bool(height) and height[0].isValid()
    (ROOT / 'portability_checks.json').write_text(json.dumps(checks, indent=2) + '\n')
    print(json.dumps(checks, indent=2))
