"""Relocate the derived candidate project, retain original layouts, check sizes/fonts."""
from pathlib import Path
import os,shutil,tempfile,json
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import *
from qgis.PyQt.QtGui import QFont,QFontInfo
HERE=Path(__file__).resolve().parent
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance()
with tempfile.TemporaryDirectory(prefix='arran_candidate_review_') as temporary:
    moved=Path(temporary)/'mapping';shutil.copytree(HERE.parent,moved)
    assert p.read(str(moved/'report_candidates/Arran_Report_Candidates.qgz'))
    assert all(l.isValid() for l in p.mapLayers().values())
    assert all(str(HERE.parent) not in l.source() for l in p.mapLayers().values())
    assert len(p.layoutManager().layouts())==19
    page_sizes=[];scales=[];minfont=100;rendered=[]
    for name in ['Report candidate / C1','Report candidate / C2']:
        layout=p.layoutManager().layoutByName(name);assert layout
        size=layout.pageCollection().pages()[0].pageSize();assert abs(size.width()-170)<.001
        page_sizes.append([size.width(),size.height()])
        maps=[i for i in layout.items() if isinstance(i,QgsLayoutItemMap)];assert len(maps)==2
        assert abs(maps[0].scale()-maps[1].scale())<.01
        for m in maps:
            scales.append(m.scale())
            background=[l for l in m.layers() if isinstance(l,QgsRasterLayer)]
            assert len(background)==1 and background[0].extent().contains(m.extent())
        for item in layout.items():
            if isinstance(item,QgsLayoutItemLabel):
                assert item.font().family()=='Times New Roman';minfont=min(minfont,item.font().pointSizeF())
        assert minfont>=7.5
        pdf=QgsLayoutExporter.PdfExportSettings();pdf.dpi=90;pdf.textRenderFormat=Qgis.TextRenderFormat.AlwaysText
        assert QgsLayoutExporter(layout).exportToPdf(str(Path(temporary)/(name.replace('/','_')+'.pdf')),pdf)==QgsLayoutExporter.Success
        rendered.append(name)
    for layout in p.layoutManager().layouts():
        for item in layout.items():
            if isinstance(item,QgsLayoutItemPicture):assert Path(item.picturePath()).is_file()
    assert p.mapLayersByName('Candidate selected support - North')[0].featureCount()==2
    assert p.mapLayersByName('Candidate selected support - South')[0].featureCount()==1
    assert p.mapLayersByName('Candidate bog support - North')[0].featureCount()==0
    assert p.mapLayersByName('Candidate bog support - South')[0].featureCount()==7
    report={'all_layers_valid_after_relocation':True,'relative_paths_and_source_insets_resolved':True,
      'candidate_layouts_rendered_after_relocation':rendered,'canonical_layouts_retained_in_derived_project':17,
      'derived_project_layouts':19,'figure_sizes_mm':page_sizes,'paired_scales':scales,
      'minimum_new_layout_label_pt':minfont,'new_layout_font_family':QFontInfo(QFont('Times New Roman')).family(),
      'background_covers_full_map_frames':True,'source_site_support_filter_checked':True,'passed':True}
    (HERE/'relocation_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
