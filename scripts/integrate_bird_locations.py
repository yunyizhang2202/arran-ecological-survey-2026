"""Join the supplied coordinate lookup and README NA evidence to current results.

No remote conversion, source edit, event reassignment, imputed zero, or
recording-effort estimate. This targeted stage leaves core analyses unchanged.
"""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'mapping/management_and_coverage/source/bird_bat_coordinates_2026-11-26'
OUT=ROOT/'results/bird_bat_integration'
OUT.mkdir(exist_ok=True)


def read(path,delimiter=','):
    return list(csv.DictReader(path.open(encoding='utf-8-sig'),delimiter=delimiter))


def save(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r)) or ['no_rows']
    with (OUT/(name+'.csv')).open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fields,lineterminator='\n');writer.writeheader();writer.writerows(rows)


def address(value):return str(value or '').strip().lstrip('/')


def run():
    inventory=read(ROOT/'results/current/birds_bats/event_inventory.csv')
    locations=read(SOURCE/'Arran_Bird_Bat_Location_Lookup_2026-11-26.csv')
    links=read(SOURCE/'Arran_Bird_Bat_Event_Location_Links_2026-11-26.csv')
    lookup={r['what3words']:r for r in locations};event_links={r['eventID']:r for r in links}
    assert len(lookup)==18 and len(event_links)==65
    assert {r['eventID'] for r in inventory}==event_links.keys()
    source_metadata=json.loads((SOURCE/'provenance.json').read_text())
    provenance_checks=[]
    for source in source_metadata['sources']:
        # Keep original source paths in the supplied archive, but resolve them
        # relative to this checkout for portability.
        relative=source['path'].split('/arran_repo/',1)[1]
        actual=hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()
        assert actual==source['sha256'],relative
        provenance_checks.append({'path':relative,'sha256':actual})
    na=json.loads((ROOT/'metadata/bird_bat_NA_evidence_2026-11-26.json').read_text())
    assert hashlib.sha256((ROOT/na['source_file']).read_bytes()).hexdigest()==na['source_sha256']
    assert "If a recording failed or didn't produce any wav files" in na['rows']['31']
    current={r['eventID']:r for r in read(ROOT/'data/raw_snapshots/bird_bat_online_2026-11-26/Sampling_Events.tsv','\t') if r.get('eventID')}
    omissions=set(na['specific_omission_events'])
    output=[]
    for row in inventory:
        link=event_links[row['eventID']];loc=lookup[link['current_source_address']]
        assert address(current[row['eventID']]['locality'])==link['current_source_address']
        assert row['source_event_row']==link['source_row'] and row['method']==link['method']
        assert link['site']==({'NS':'North','SS':'South'}[row['site']])
        for field in ['decimalLatitude','decimalLongitude','coordinateUncertaintyInMeters']:
            assert link[field]==loc[field]
        assert link['coordinateUncertaintyInMeters']=='', 'Do not invent survey GPS accuracy'
        missing=row['coverage']=='NA_or_blank_only'
        if missing and row['eventID'] in omissions:
            state='entry_omission_unresolved'
            interpretation='Previously explicitly reported entry omission; retain pending specific result or recording evidence. General README rule does not silently override this history.'
            basis='Prior coordinating handoff entry-omission confirmation; online values read 26-Nov remain NA'
        elif missing:
            state='recording_data_unavailable'
            interpretation='Source README: failed recording or no WAV files; this period has no recording data. No non-detection inferred.'
            basis='data/raw/birds_bats.xlsx:README:B31 (preserved 24-Nov complete snapshot)'
        else:
            state='result_rows_available_runtime_unverified'
            interpretation='Taxon result rows exist; complete successful operating duration not established.'
            basis='Current status-based result inventory'
        result=dict(row)|{'recording_data_state':state,'NA_interpretation':interpretation,'recording_state_basis':basis,
                          'current_source_address':link['current_source_address'],'source_snapshot_address':link['source_snapshot_address'],
                          'source_correction_applied':link['source_correction_applied'],'decimalLatitude':link['decimalLatitude'],
                          'decimalLongitude':link['decimalLongitude'],'geodeticDatum':'WGS84','coordinateUncertaintyInMeters':'',
                          'inside_declared_plot':link['inside_declared_plot'],'distance_to_declared_plot_m':link['distance_to_declared_plot_m'],
                          'spatial_review':link['spatial_review'],'conversion_source':link['conversion_source'],
                          'conversion_date':link['conversion_date'],'effective_audio_seconds':'',
                          'coordinate_interpretation':'Converted survey address; field positioning uncertainty unknown; no snapping; not animal coordinates'}
        output.append(result)
    save('event_location_and_recording_status',output)
    save('NA_event_status',[r for r in output if r['coverage']=='NA_or_blank_only'])
    summary=[];audio_number=0
    for loc in locations:
        events=[r for r in output if r['current_source_address']==loc['what3words']]
        assert events and len(events)==int(loc['event_count'])
        assert len({r['method']=='point_count' for r in events})==1
        pc=events[0]['method']=='point_count'
        if pc:
            ids={r['station'] for r in events};assert len(ids)==1;location_id=next(iter(ids))
        else:audio_number+=1;location_id=f'A{audio_number:02d}'
        available=sum(r['recording_data_state']=='result_rows_available_runtime_unverified' for r in events)
        unavailable=sum(r['recording_data_state']=='recording_data_unavailable' for r in events)
        omission=sum(r['recording_data_state']=='entry_omission_unresolved' for r in events)
        state=('detections_and_unavailable_or_missing' if available and unavailable+omission else
               'reported_detection' if available else 'entry_omission_unresolved' if omission else 'recording_data_unavailable')
        summary.append(dict(loc)|{'location_id':location_id,'survey_method':'bird_point_count' if pc else 'acoustic',
                                  'processing_methods':' | '.join(sorted({r['method'] for r in events})),
                                  'events_with_results':available,'events_recording_data_unavailable':unavailable,
                                  'events_prior_entry_omission':omission,'location_result_state':state,
                                  'device_count':'','device_identity':'Not inferred from an address or bird/bat processing events'})
    save('survey_location_summary',summary)
    occurrences=read(ROOT/'results/current/birds_bats/occurrences.csv')
    orphan=[r for r in occurrences if r['event_match']=='False']
    assert len(orphan)==1 and orphan[0]['eventID']=='SS-BBS-AUBA-E139-1'
    targets=[]
    for key in sorted(omissions):
        row=next(r for r in output if r['eventID']==key)
        assert row['coverage']=='NA_or_blank_only' and row['recording_data_state']=='entry_omission_unresolved'
        targets.append({'eventID':key,'source_row':516 if key.endswith('E159-2') else 517,
                        'current_evidence':'NA source row and prior explicit entry-omission history; no corresponding raw output available in the selected inputs',
                        'action':'Preserve NA and separate omission state. No inferred zero or new group question.',
                        'result_filled':False})
    targets.append({'eventID':orphan[0]['eventID'],'source_row':orphan[0]['source_row'],
                    'current_evidence':'Nyctalus leisleri, occurrenceStatus 1; no event definition or original recording/deployment file in selected inputs',
                    'action':'Retain occurrence only, without map coordinates or effort. Do not assign to a similarly named event.',
                    'result_filled':False})
    followup_file=ROOT/'metadata/bird_bat_target_followup_2026-11-26_afternoon.json'
    if followup_file.exists():
        followup=json.loads(followup_file.read_text())
        assert {r['eventID'] for r in followup['checks']}=={r['eventID'] for r in targets}
        for row in targets:
            row.update({'last_external_verification':followup['coordinating_verification_time'],
                        'verification_source':'Coordinator direct online inspection; accepted evidence package version 1',
                        'verification_metadata':str(followup_file.relative_to(ROOT))})
    save('target_record_review',targets)
    state_counts=collections.Counter(r['recording_data_state'] for r in output)
    assert state_counts['recording_data_unavailable']==3 and state_counts['entry_omission_unresolved']==2
    assert len(summary)==18 and sum(r['survey_method']=='bird_point_count' for r in summary)==6
    assert sum(r['survey_method']=='acoustic' for r in summary)==12
    assert sum(r['inside_declared_plot']=='False' for r in summary)==3
    assert {r['current_source_address'] for r in output}==lookup.keys()
    assert 'requiring.spread.cyber' not in lookup and sum(r['source_correction_applied']=='True' for r in output)==2
    assert all(not r['effective_audio_seconds'] for r in output)
    report={'dispatch_key':'ARRAN-DISPATCH-FINAL-2026-11-26','checked_at':'2026-11-26','coordinate_package_version':1,
            'events_joined':len(output),'unique_addresses':len(summary),'point_count_visits':12,'point_count_stations':6,
            'acoustic_processing_events':53,'acoustic_address_locations':12,'outside_declared_plot_locations':3,
            'outside_declared_plot_events':sum(r['inside_declared_plot']=='False' for r in output),
            'NA_recording_states':dict(state_counts),'README_source_row':'README!B31, complete 24-Nov XLSX snapshot',
            'all_five_NA_unimputed':True,'orphan_retained_unassigned':True,'source_address_corrections_preserved':True,
            'effective_audio_seconds_not_estimated':True,'raw_recordings_or_operating_logs_available':False,
            'raw_record_check_scope':'Only the two known omission events and the orphan; selected existing tables, archive notes and filenames checked; no new external query.',
            'source_provenance_hashes_verified':provenance_checks,
            'coordinate_input_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(SOURCE.iterdir()) if f.is_file()},
            'passed':True}
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if not k.endswith('hashes') and k!='source_provenance_hashes_verified'},indent=2))


if __name__=='__main__':run()
