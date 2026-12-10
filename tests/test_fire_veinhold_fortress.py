"""Fortress review evidence must bind the actual candidate and visible pictures."""
from pathlib import Path
import json,tempfile,unittest,copy,math
from unittest.mock import patch
from PIL import Image
from tools import fire_veinhold_fortress_assets as assets
from tools import review_fire_veinhold_fortress as review
from tools.prepare_fire_veinhold_fortress import rejected_control

class FortressEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def write(self,p,value):
        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value));return p
    def test_large_view_selection_is_batched_without_losing_or_reordering_views(self):
        names=['exterior_inspection_'+str(i)+'_moonlit' for i in range(60)]
        batches=assets.proof_batches(names)
        self.assertEqual([n for batch in batches for n in batch],names)
        self.assertTrue(all(len(','.join(batch))<=160 for batch in batches))
        with self.assertRaises(ValueError):assets.proof_batches(['x'*161])
    def test_temporal_identity_rejects_other_candidate_bank_source_or_sample_rate(self):
        manifest={'candidate_id':'fortress-fixture','source_freeze_sha256':'source','fps':60}
        report={'candidate_id':'fortress-fixture','source_freeze_sha256':'source','manifest_sha256':'bank','fps':60}
        review.validate_temporal_identity(report,manifest,'bank','source')
        for field in report:
            with self.subTest(field=field):
                bad={**report,field:30 if field=='fps' else 'other'}
                with self.assertRaises(AssertionError):review.validate_temporal_identity(bad,manifest,'bank','source')
    def test_duplicate_comparisons_cannot_replace_a_required_angle(self):
        correct={'comparisons':[{'case':v} for v in sorted(review.required_comparison_cases())],'silhouette_overlays':[{'case':v} for v in sorted(review.required_overlay_cases())]}
        review.validate_comparison_coverage(correct)
        for field in correct:
            bad=copy.deepcopy(correct);bad[field][-1]=bad[field][0]
            with self.subTest(field=field),self.assertRaises(AssertionError):review.validate_comparison_coverage(bad)
    def test_negative_control_requires_intended_assertion_not_any_crash_or_source_line(self):
        expected='18x8 traffic prism blocked'
        self.assertTrue(rejected_control(1,"Traceback\nAssertionError: ('18x8 traffic prism blocked', 'Merovar')",expected))
        for status,output in [(0,'AssertionError: '+expected),(1,"assert x, '"+expected+"'\nValueError: malformed scene"),(139,'Segmentation fault; '+expected),(1,'AssertionError: wrong geometry\nsource: '+expected)]:
            with self.subTest(output=output):self.assertFalse(rejected_control(status,output,expected))
    def source_fixture(self):
        b=self.root/'source';ref=b/'reference';ref.mkdir(parents=True);(ref/'approved.png').write_bytes(b'approved visual target')
        manifest=self.write(ref/'reference_manifest_R1.json',{'files':[{'path':'approved.png','sha256':assets.sha(ref/'approved.png')}]});digest=assets.sha(manifest)
        self.write(ref/'approval.json',{'status':'user_approved_reference_art_and_construction_controls','reference_manifest':{'path':manifest.name,'sha256':digest}})
        self.write(b/'reference_contract.json',{'reference_manifest_sha256':digest});self.write(b/'scene_config.json',{'candidate_id':'fixture'});(b/'model.py').write_text('geometry = 1\n')
        c=assets.contract
        with patch.object(c,'HERE',b),patch.object(c,'ROOT',self.root):
            freeze={'candidate_id':'fixture','files':[{'path':str(p.relative_to(self.root)),'sha256':assets.sha(p)} for p in c.source_files()],'accepted_dependencies':[]};self.write(b/'source_freeze.json',freeze)
        return b
    def test_approved_reference_bytes_and_pin_are_checked_independently(self):
        b=self.source_fixture();c=assets.contract
        with patch.object(c,'HERE',b),patch.object(c,'ROOT',self.root):
            self.assertTrue(c.check_approved_references());(b/'reference/approved.png').write_bytes(b'unapproved redesign')
            with self.assertRaisesRegex(AssertionError,'Approved reference file changed'):c.check_approved_references()
            m=b/'reference/reference_manifest_R1.json';self.write(m,{'files':[{'path':'approved.png','sha256':assets.sha(b/'reference/approved.png')}]})
            a=json.loads((b/'reference/approval.json').read_text());a['reference_manifest']['sha256']=assets.sha(m);self.write(b/'reference/approval.json',a)
            with self.assertRaisesRegex(AssertionError,'Approved reference target changed'):c.check_approved_references()
    def test_source_inventory_and_geometry_changes_invalidate_freeze(self):
        b=self.source_fixture();c=assets.contract
        with patch.object(c,'HERE',b),patch.object(c,'ROOT',self.root):
            c.check_source();old=(b/'model.py').read_bytes();(b/'model.py').write_text('geometry = 2\n')
            with self.assertRaises(AssertionError):c.check_source()
            (b/'model.py').write_bytes(old);(b/'extra_mesh.blend').write_bytes(b'new unreviewed geometry')
            with self.assertRaisesRegex(AssertionError,'inventory changed'):c.check_source()
    def test_derived_palette_is_bound_separately_from_raw_3d_freeze(self):
        b=self.source_fixture();c=assets.contract
        with patch.object(c,'HERE',b),patch.object(c,'ROOT',self.root):
            before=c.check_source();self.write(b/'palette.json',[0]*768);self.assertEqual(c.check_source(),before)
    def reproduction_fixture(self):
        b=self.root/'review';raw=b/'raw_proof/exterior_southwest_moonlit.png';raw.parent.mkdir(parents=True);saved=b/'saved.png'
        Image.new('RGB',(480,320),'#243445').save(raw);saved.write_bytes(raw.read_bytes());digest=assets.sha(raw)
        proof={'candidate_id':'fixture','source_freeze_sha256':'source','blend_sha256':'blend','raw_pictures':{'exterior_southwest_moonlit.png':digest}}
        r={'candidate_id':'fixture','source_freeze_sha256':'source','blend_sha256':'blend','render':'saved.png','render_sha256':assets.sha(saved),'reference_raw_sha256':digest,'RGB_exact':True,'pass':True}
        self.write(b/'render_validation.json',proof);self.write(b/'saved_scene_reproduction.json',r);return b,r
    def test_reproduction_recomputes_rgb_even_if_report_hash_is_updated(self):
        b,r=self.reproduction_fixture();review.validate_reproduction(b);Image.new('RGB',(480,320),'#aa3300').save(b/'saved.png');r['render_sha256']=assets.sha(b/'saved.png');self.write(b/'saved_scene_reproduction.json',r)
        with self.assertRaisesRegex(AssertionError,'RGB differs'):review.validate_reproduction(b)
    def test_reproduction_rejects_stale_raw_proof_and_path_escape(self):
        b,r=self.reproduction_fixture();Image.new('RGB',(480,320),'white').save(b/'raw_proof/exterior_southwest_moonlit.png')
        with self.assertRaises(AssertionError):review.validate_reproduction(b)
        r['render']='../escape.png';(self.root/'escape.png').write_bytes((b/'saved.png').read_bytes());r['render_sha256']=assets.sha(self.root/'escape.png');self.write(b/'saved_scene_reproduction.json',r)
        with self.assertRaises(AssertionError):review.validate_reproduction(b)
    def raw_fixture(self):
        source=self.root/'source';source.mkdir();(source/'fortress_assembly.blend').write_bytes(b'blend')
        raw=self.root/'raw';raw.mkdir();Image.new('RGB',(480,320),'#345678').save(raw/'view.png');Image.new('L',(480,320),255).save(raw/'mask.png')
        masks={g:{'path':'mask.png','sha256':assets.sha(raw/'mask.png'),'source_rgb_sha256':assets.sha(raw/'view.png')} for g in ['stone','paving','metal','copper','amber','cloth','warning','geometry']}
        report={'candidate_id':'fixture','source_freeze_sha256':'source','blend_sha256':assets.sha(source/'fortress_assembly.blend'),'source_unchanged':True,'rendered_files':{'view.png':assets.sha(raw/'view.png')},'frame_times_seconds':[1.],'cameras':{'view':{'lens':40}},'semantic_masks':{'view':masks}}
        self.write(raw/'raw_proof_fixture.json',report);return source,raw,report
    def test_black_camera_picture_cannot_pass_even_with_matching_hashes(self):
        source,raw,r=self.raw_fixture();Image.new('RGB',(480,320),'black').save(raw/'view.png');digest=assets.sha(raw/'view.png');r['rendered_files']['view.png']=digest
        for group in r['semantic_masks']['view'].values():group['source_rgb_sha256']=digest
        self.write(raw/'raw_proof_fixture.json',r)
        with patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            with self.assertRaisesRegex(AssertionError,'Black inspection render'):assets.render_inventory(raw)
    def test_mask_must_bind_current_beauty_and_stay_in_raw_directory(self):
        source,raw,r=self.raw_fixture()
        with patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            assets.render_inventory(raw)
            r['semantic_masks']['view']['stone']['source_rgb_sha256']='old beauty';self.write(raw/'raw_proof_fixture.json',r)
            with self.assertRaisesRegex(AssertionError,'Stale semantic'):assets.render_inventory(raw)
            r['semantic_masks']['view']['stone']['source_rgb_sha256']=assets.sha(raw/'view.png');r['semantic_masks']['view']['stone']['path']='../outside.png';(self.root/'outside.png').write_bytes((raw/'mask.png').read_bytes());self.write(raw/'raw_proof_fixture.json',r)
            with self.assertRaises(AssertionError):assets.render_inventory(raw)

    def test_paving_requires_its_own_bound_training_mask(self):
        source,raw,r=self.raw_fixture();del r['semantic_masks']['view']['paving'];self.write(raw/'raw_proof_fixture.json',r)
        with patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            with self.assertRaisesRegex(AssertionError,'Missing semantic group'):assets.render_inventory(raw)
    def test_architectural_elevation_requires_visible_geometry_not_bright_terrain(self):
        source,raw,r=self.raw_fixture();name='compound_elevation_east'
        (raw/'view.png').rename(raw/(name+'.png'));r['rendered_files']={name+'.png':r['rendered_files']['view.png']}
        r['semantic_masks']={name:r['semantic_masks']['view']};r['cameras']={name:{'lens':40,'excluded_collections':['TERRAIN','FITTED_GEOLOGY','SCRUB','SEA'],'visible_owned_components':['KEEP','B1','B2','C','D','WALLS','RESERVOIR']}}
        geometry=raw/'geometry.png';Image.new('L',(480,320),0).save(geometry);r['semantic_masks'][name]['geometry']={**r['semantic_masks'][name]['geometry'],'path':geometry.name,'sha256':assets.sha(geometry)};self.write(raw/'raw_proof_fixture.json',r)
        with patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            with self.assertRaisesRegex(AssertionError,'insufficient visible geometry'):assets.render_inventory(raw)
            Image.new('L',(480,320),255).save(geometry);r['semantic_masks'][name]['geometry']['sha256']=assets.sha(geometry);self.write(raw/'raw_proof_fixture.json',r);assets.render_inventory(raw)
            r['cameras'][name]['excluded_collections']=[];self.write(raw/'raw_proof_fixture.json',r)
            with self.assertRaisesRegex(AssertionError,'explicit terrain isolation'):assets.render_inventory(raw)

    def test_alarm_seam_matches_internal_blinks_while_smooth_loops_stay_strict(self):
        import numpy as np
        from tools.analyze_fire_veinhold_material_motion import loop_transition_guard
        states=[3 if (i//30)%2 else 0 for i in range(240)]
        differences=np.array([.2 if states[i]!=states[i-1] else .0001 for i in range(1,240)])
        with self.assertRaises(AssertionError):loop_transition_guard(differences,.2)
        result=loop_transition_guard(differences,.2,states)
        self.assertEqual(result['matching_transition_indices'],[60,120,180]);self.assertAlmostEqual(result['seam_to_matching_transition_ratio'],1)
        for seam in [.01,.4]:
            with self.subTest(seam=seam),self.assertRaises(AssertionError):loop_transition_guard(differences,seam,states)
        for bad in [states[:-1],[0]*240,[0]*239+[3]]:
            with self.subTest(states=bad[:2]),self.assertRaises(AssertionError):loop_transition_guard(differences,.2,bad)
        loop_transition_guard(np.full(20,.01),.01)
        with self.assertRaises(AssertionError):loop_transition_guard(np.full(20,.01),.05)

    def test_low_camera_requires_recipe_and_measured_pose_even_when_media_hashes_match(self):
        from tools import fire_veinhold_fortress_capture as capture
        source,raw,r=self.raw_fixture();name='low_orbit/0000';target=raw/(name+'.png');target.parent.mkdir();(raw/'view.png').rename(target)
        r['rendered_files']={name+'.png':r['rendered_files']['view.png']};r['semantic_masks']={name:r['semantic_masks']['view']}
        policy={'version':1,'candidate_id':'fixture','source_freeze_sha256':'source','low_orbit':{'fps':60,'duration_seconds':5,'span_degrees':180,'start_degrees':0,'radius_m':1000,'height_offset_m':105,'center_xyz':[-825,-725,55],'target_offset_m':5,'lens_mm':38}}
        self.write(self.root/'camera.json',policy)
        camera={'position':[-825,275,160],'rotation_euler':[-math.atan2(1000,100),0,0],'type':'PERSP','lens':38};r['cameras']={name:camera};binding={'recipe_sha256':'bound'}
        with patch.object(capture,'RECIPE',self.root/'camera.json'),patch.object(capture,'signature',return_value=binding),patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            self.write(raw/'raw_proof_fixture.json',r)
            with self.assertRaisesRegex(AssertionError,'capture recipe'):assets.render_inventory(raw)
            r['capture_recipe']=binding;self.write(raw/'raw_proof_fixture.json',r);assets.render_inventory(raw)
            for field,value in [('position',[-824,275,160]),('rotation_euler',[0,0,0]),('lens',24),('type','ORTHO')]:
                bad=copy.deepcopy(r);bad['cameras'][name][field]=value;self.write(raw/'raw_proof_fixture.json',bad)
                with self.subTest(field=field),self.assertRaises(AssertionError):assets.render_inventory(raw)
            bad=copy.deepcopy(r);bad['capture_recipe']={'recipe_sha256':'stale'};self.write(raw/'raw_proof_fixture.json',bad)
            with self.assertRaisesRegex(AssertionError,'capture recipe'):assets.render_inventory(raw)

    def test_delivery_budget_is_bound_to_candidate_and_source_before_final_review(self):
        record={'candidate_id':'fixture','source_freeze_sha256':'source','planning_target_bytes':96,'delivery_cap_bytes':160,'reason':'Measured complete lossless delivery.','status':'declared_for_final_independent_review_before_acceptance'}
        with patch.object(assets,'REVIEW',self.root),patch.object(assets,'config',return_value={'candidate_id':'fixture','budgets':{'source_and_playback_bytes':96}}),patch.object(assets,'source_check',return_value='source'):
            self.write(self.root/'delivery_budget.json',record);self.assertEqual(assets.delivery_budget_bytes(),160)
            for field,value in [('candidate_id','other'),('source_freeze_sha256','stale'),('planning_target_bytes',42),('delivery_cap_bytes',0),('reason',''),('status','already_approved')]:
                with self.subTest(field=field):
                    self.write(self.root/'delivery_budget.json',{**record,field:value})
                    with self.assertRaises(AssertionError):assets.delivery_budget_bytes()

    def test_duplicate_inconsistent_mask_or_camera_reports_are_rejected(self):
        source,raw,r=self.raw_fixture()
        with patch.object(assets,'SOURCE',source),patch.object(assets,'config',return_value={'candidate_id':'fixture'}),patch.object(assets,'source_check',return_value='source'):
            bad=copy.deepcopy(r);bad['cameras']['view']['lens']=60;self.write(raw/'raw_proof_other.json',bad)
            with self.assertRaisesRegex(AssertionError,'Conflicting camera'):assets.render_inventory(raw)
            bad=copy.deepcopy(r);Image.new('L',(480,320),0).save(raw/'other_mask.png');bad['semantic_masks']['view']['stone'].update(path='other_mask.png',sha256=assets.sha(raw/'other_mask.png'));self.write(raw/'raw_proof_other.json',bad)
            with self.assertRaisesRegex(AssertionError,'Conflicting semantic'):assets.render_inventory(raw)

    def test_observed_slate_and_brown_palette_shifts_are_rejected(self):
        from tools.fire_veinhold_fortress_palette import known_color_checks
        remaining=[(71,56,62),(66,50,54),(235,51,31),(255,91,59),
                   (76,93,123),(80,99,132),(83,104,137)]
        known_color_checks([(100,105,113),(63,32,18)]+remaining)
        with self.assertRaisesRegex(AssertionError,'architectural shade lost'):
            known_color_checks([(117,101,117),(63,32,18)]+remaining)
        with self.assertRaisesRegex(AssertionError,'Warm inlet shifted burgundy'):
            known_color_checks([(100,105,113),(73,21,28)]+remaining)
        with self.assertRaisesRegex(AssertionError,'Neutral slate shifted mauve'):
            known_color_checks([(110,103,113),(63,32,18)]+remaining)

    def test_observed_warning_core_loss_and_muted_shadow_shifts_are_rejected(self):
        from tools.fire_veinhold_fortress_palette import known_color_checks
        base=[(100,105,113),(63,32,18),(71,56,62),(66,50,54),
              (76,93,123),(80,99,132),(83,104,137)]
        known_color_checks(base+[(235,51,31),(255,91,59)])
        with self.assertRaisesRegex(AssertionError,'architectural shade lost'):
            known_color_checks(base+[(245,70,45)])
        with self.assertRaisesRegex(AssertionError,'Warning bright core collapsed'):
            known_color_checks(base+[(244,61,41),(244,79,47)])
        with self.assertRaisesRegex(AssertionError,'architectural shade lost'):
            known_color_checks([(100,105,113),(63,32,18),(71,62,64),(61,55,57),(235,51,31),(255,91,59),
                                (76,93,123),(80,99,132),(83,104,137)])

    def test_blue_roof_guard_rejects_purple_bins_with_valid_neutral_gray(self):
        from tools.fire_veinhold_fortress_palette import known_color_checks
        base=[(100,105,113),(63,32,18),(71,56,62),(66,50,54),(235,51,31),(255,91,59)]
        # Actual low/median/high luminance pixels from the reported roof patch.
        known_color_checks(base+[(76,93,123),(80,99,132),(83,104,137)])
        with self.assertRaisesRegex(AssertionError,'cool_slate_'):
            known_color_checks(base+[(70,84,112),(88,82,112)])
        # A small RGB error also needs the source's blue hue relationship.
        with self.assertRaisesRegex(AssertionError,'Cool slate shifted hue'):
            known_color_checks(base+[(86,90,124),(83,104,137)])

    def test_value_stratification_retains_rare_actual_gray(self):
        import numpy as np
        from tools.fire_veinhold_fortress_palette import stratified_actual_colors
        pixels=np.array([(15,17,22)]*10000+[(100,105,113)],dtype=np.uint8)
        colors=stratified_actual_colors(pixels,20)
        self.assertIn((100,105,113),colors)
        self.assertTrue(set(colors)<={(15,17,22),(100,105,113)})

    def test_palette_preserves_inherited_entries_and_requires_paving_training(self):
        import numpy as np
        from tools.fire_veinhold_fortress_palette import architectural_palette,RAMP_COUNTS
        inherited=[(i,i,i) for i in range(128)]
        samples=np.array([(v,v+2,v+5) for v in range(0,130,5)]+
                         [(100,105,113),(63,32,18),(73,21,28),(180,110,40),(235,51,31),(255,91,59),(71,56,62),(66,50,54),
                          (76,93,123),(80,99,132),(83,104,137)],dtype=np.uint8)
        groups={name:samples.copy() for name in RAMP_COUNTS}
        groups['warning']=np.array([(40,30,32)]*10000+[(235,51,31)]*100+[(255,91,59)]*40,dtype=np.uint8)
        colors,report=architectural_palette(inherited,groups,samples)
        self.assertEqual(len(colors),256);self.assertEqual(colors[:128],inherited)
        self.assertEqual(len(report['known_color_checks']),9)
        self.assertEqual(report['cool_reserved_slots'],10)
        self.assertEqual(report['cool_luma_range'],160)
        self.assertEqual(report['warning_state_slots'],{'bright_core':1,'active_red_face':3,'unlit':2})
        incomplete=dict(groups);incomplete['warning']=np.array([(40,30,32),(235,51,31)],dtype=np.uint8)
        with self.assertRaisesRegex(AssertionError,'bright core'):
            architectural_palette(inherited,incomplete,samples)
        del groups['paving']
        with self.assertRaisesRegex(AssertionError,'material-ID training group'):
            architectural_palette(inherited,groups,samples)

    def test_beacon_mount_report_rejects_old_source_missing_faces_and_occluded_cores(self):
        control=json.loads((assets.SOURCE/'reference/construction_controls_R1.json').read_text());x,y,w,h=control['fixed_site']['world_xywh'];r=control['proposed']['corner_towers']['footprint_width']/2
        corners=[]
        for xx in [x+r,x+w-r]:
            for yy in [y+r,y+h-r]:
                corners.append({'center_xy':[xx,yy],'tower_top_m':32.,'platform_tops_m':[27.]*4,'side_glass_bottom_m':27.44,'platform_cap_faces':[{'material':'fv_copper','height_m':27.,'vertices':8}],'clear_core_rays':[{'glass_center':[xx+n[0]*3.84,yy+n[1]*3.84,64.24+n[2]*2.7],'first_hit':[xx+n[0]*3.9,yy+n[1]*3.9,64.24+n[2]*2.76],'outward_normal':list(n),'material':'fv_warning'} for n in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]]})
        correct={'candidate_id':assets.config()['candidate_id'],'source_freeze_sha256':'source','blend_sha256':'blend','audit_script_sha256':assets.sha(assets.ROOT/'tools/audit_fortress_beacons.py'),'pass':True,'source_unchanged':True,'corners':corners,'negative_controls':[{'defect':'buried_warning_lens','rejected':True,'exit_code':1,'output_tail':'AssertionError: beacon glass core occluded'},{'defect':'coincident_platform_cap','rejected':True,'exit_code':1,'output_tail':'AssertionError: corner platform coincident caps'}]}
        review.validate_beacon_report(correct,'source','blend')
        mutations=[lambda d:d.update(source_freeze_sha256='old'),lambda d:d['corners'].pop(),lambda d:d['corners'][0]['clear_core_rays'].pop(),lambda d:d['corners'][0]['clear_core_rays'][0].update(material='fv_stone'),lambda d:d['corners'][0].update(tower_top_m=31.9),lambda d:d['corners'][0].update(side_glass_bottom_m=26.9),lambda d:d['negative_controls'][0].update(output_tail='ValueError: beacon glass core occluded'),lambda d:d['corners'][0]['clear_core_rays'].__setitem__(4,copy.deepcopy(d['corners'][0]['clear_core_rays'][0])),lambda d:d['corners'][0]['platform_cap_faces'].append({'material':'fv_stone','height_m':27.,'vertices':8})]
        for index,mutate in enumerate(mutations):
            bad=copy.deepcopy(correct);mutate(bad)
            with self.subTest(index=index),self.assertRaises(AssertionError):review.validate_beacon_report(bad,'source','blend')
