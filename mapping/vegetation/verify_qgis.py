"""Check the saved QGIS project after moving the entire package."""
from pathlib import Path
import tempfile,shutil,os,json
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsApplication,QgsProject
R=Path(__file__).resolve().parent
app=QgsApplication([],False);app.initQgis()
with tempfile.TemporaryDirectory(prefix='arran_map_check_') as td:
    d=Path(td)/'relocated';shutil.copytree(R,d)
    p=QgsProject.instance();assert p.read(str(d/'Arran_Vegetation_Positions.qgz'))
    bad=[l.name() for l in p.mapLayers().values() if not l.isValid()];assert not bad,bad
    for l in p.mapLayers().values():
        assert str(R) not in l.source(),l.source()
    counts={l.name():l.featureCount() for l in p.mapLayers().values() if hasattr(l,'featureCount')}
    assert counts['Vegetation positions by habitat group']==73
    assert counts['Distant source positions - review']==2
    assert counts['Occurrence rows without usable coordinates']==13
    assert counts['Prepared vegetation occurrence rows']==368
    assert len(p.layoutManager().layouts())==1
    checks={'all_layers_valid_after_relocation':True,'relative_sources':True,'vector_counts':counts,'layouts':1}
    (R/'portability_checks.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
