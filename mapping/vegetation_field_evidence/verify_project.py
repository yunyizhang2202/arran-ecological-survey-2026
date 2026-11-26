"""Relocate the continued project and render only the two changed layouts."""
from pathlib import Path
import json,shutil,tempfile,os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsApplication,QgsProject,QgsLayoutItemPicture,QgsLayoutExporter
HERE=Path(__file__).resolve().parent
app=QgsApplication([],False);app.initQgis()
with tempfile.TemporaryDirectory(prefix='arran_vegetation_relocate_') as temporary:
    moved=Path(temporary)/'mapping';shutil.copytree(HERE.parent,moved)
    p=QgsProject.instance();assert p.read(str(moved/'phase1_working/Arran_Phase1_Working.qgz'))
    assert all(l.isValid() for l in p.mapLayers().values())
    assert all(str(HERE.parent) not in l.source() for l in p.mapLayers().values())
    assert len(p.layoutManager().layouts())==17
    kinds={'transect_segment':('Reported vegetation transect segments',5),
           'stream_reference':('Topographic stream references - schematic',6),
           'field_entrance':('Field entrances - not adopted core paths',2),
           'inaccessible_sketch':('Reported inaccessible sketch - visible extent',1)}
    for kind,(name,count) in kinds.items():
        layer=p.mapLayersByName(name)[0];assert layer.featureCount()==count
        for f in layer.getFeatures():
            assert f.geometry().isGeosValid() and str(f['field_position_uncertainty_m']) in ['','NULL']
            assert 'schematic' in f['verification_status']
    pictures=[];rendered=[]
    for name in ['Survey locations / vegetation','Management / South']:
        layout=p.layoutManager().layoutByName(name);assert layout
        items=[x for x in layout.items() if isinstance(x,QgsLayoutItemPicture)]
        assert len(items)==1
        for item in items:
            image=Path(item.picturePath());assert image.is_file(),str(image)
            assert str(HERE.parent) not in str(image)
            pictures.append(str(image.relative_to(moved)))
        export=QgsLayoutExporter(layout);settings=QgsLayoutExporter.PdfExportSettings();settings.dpi=90
        assert export.exportToPdf(str(Path(temporary)/(name.replace('/','_')+'.pdf')),settings)==QgsLayoutExporter.Success
        rendered.append(name)
    assert p.mapLayersByName('Bird and bat survey address locations (18)')[0].featureCount()==18
    assert p.mapLayersByName('Habitat polygons - editable')[0].featureCount()==7
    report={'all_layers_valid_after_relocation':True,'no_original_absolute_source_paths':True,
            'relative_picture_paths_resolved':pictures,'changed_layouts_rendered_from_relocated_copy':rendered,
            'total_layouts':17,'bird_bat_address_locations':18,'provisional_habitat_units':7,
            'source_sketch_feature_counts':{k:n for k,(_,n) in kinds.items()},'passed':True}
    (HERE/'relocation_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
