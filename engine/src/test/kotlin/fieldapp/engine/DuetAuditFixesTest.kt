package fieldapp.engine

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlin.test.assertTrue

/**
 * Fixes from Duet's accuracy sweep (field-app-audit-03, 2026-12-15) and the Dec 6 review items it re-confirmed.
 * Each finding was re-read at its source before the fix; see docs/DATA-CHANGES.md.
 */
class DuetAuditFixesTest {
    private val gasTemplates = listOf("boiler-hot-water", "boiler-steam-low-pressure", "furnace-gas", "rtu-gas-electric", "split-ac-hp")
    private val splitTemplates = listOf("rtu-gas-electric", "rtu-heat-pump", "split-ac-hp", "wall-mount-ac")

    private fun ck(t: Template, asset: Map<String, Any?>, values: Map<String, Any?>, elev: Double = 5000.0, overlays: List<Template> = emptyList()) =
        CheckEngine(t, asset, mapOf("site_elevation_ft" to elev), values, computer = TestData.computer, overlays = overlays)
    private fun ck(id: String, asset: Map<String, Any?> = emptyMap(), values: Map<String, Any?> = emptyMap(), elev: Double = 5000.0) =
        ck(TestData.template(id), asset, values, elev)
    private fun sev(id: String, fid: String, v: Double, asset: Map<String, Any?> = emptyMap(), elev: Double = 5000.0) =
        ck(id, asset, mapOf(fid to v), elev).evaluate(fid).severity
    private fun num(c: CheckEngine, fid: String, inst: Int? = null) = CheckEngine.numberOf(c.get(fid, inst))
    private fun near(exp: Double, got: Double?, tol: Double, msg: String = "") = assertTrue(got != null && abs(exp - got) <= tol, "$msg expected $exp got $got")
    private fun indoor(t: String, k: String) = if (t == "split-ac-hp") "indoor.$k" else k

    /** GAS-1: BPI 2012 - flue CO above 100 ppm (as measured) is stop work whatever the draft result. */
    @Test fun flueCoAbove100IsStopWork() {
        for (t in gasTemplates) {
            assertEquals(Severity.WATCH, sev(t, "cb_co_asmeasured", 100.0), t)
            assertEquals(Severity.CRITICAL, sev(t, "cb_co_asmeasured", 101.0), t)
            assertEquals(Severity.CRITICAL, sev(t, "cb_co_asmeasured", 450.0), t)
            assertTrue("stop work" in ck(t, values = mapOf("cb_co_asmeasured" to 150.0)).evaluate("cb_co_asmeasured").bandText!!, t)
        }
    }

    /** GAS-2: atmospheric draft is judged by the BPI Pa minimum only; the Testo in. w.c. range stays for induced draft. */
    @Test fun atmosphericDraftNotFlaggedByTestoRange() {
        for (t in gasTemplates) {
            val key = indoor(t, "heat_type")
            assertNull(sev(t, "cb_draft_inwc", -0.012, mapOf(key to "atmospheric")), t)
            assertEquals(Severity.WATCH, sev(t, "cb_draft_inwc", -0.012, mapOf(key to "induced")), t)
            assertEquals(Severity.OK, sev(t, "cb_draft_inwc", -0.03, mapOf(key to "induced")), t)
        }
    }

    /** GAS-3: Lennox SureLight 0.4 uA is the drop-out value itself; Resideo bands unchanged. */
    @Test fun lennoxFlameDropOut() {
        for (t in gasTemplates) {
            val lennox = mapOf(indoor(t, "flame_control") to "lennox_surelight")
            assertEquals(Severity.CRITICAL, sev(t, "gh_flame_ua", 0.4, lennox), t)
            assertEquals(Severity.WATCH, sev(t, "gh_flame_ua", 0.45, lennox), t)
            assertEquals(Severity.WATCH, sev(t, "gh_flame_ua", 1.4, lennox), t)
            assertEquals(Severity.OK, sev(t, "gh_flame_ua", 1.5, lennox), t)
            val resideo = mapOf(indoor(t, "flame_control") to "hon_s8610u")
            assertEquals(Severity.CRITICAL, sev(t, "gh_flame_ua", 0.9, resideo), t)
            assertEquals(Severity.WATCH, sev(t, "gh_flame_ua", 1.0, resideo), t)
        }
    }

    /** GAS-5: LP examples only when the fuel is LP; a blank fuel gets neutral text. */
    @Test fun inletPressureTextFollowsFuel() {
        for (t in gasTemplates) for (fid in listOf("gh_inlet_static", "gh_inlet_run")) {
            fun text(fuel: String?) = ck(t, if (fuel == null) emptyMap() else mapOf(indoor(t, "fuel") to fuel), mapOf(fid to 7.0)).evaluate(fid).target!!.text
            assertTrue(text(null).startsWith("Set the fuel"), "$t $fid")
            assertTrue(text("lp").startsWith("LP:"), "$t $fid")
            assertTrue(text("ng").startsWith("Natural gas"), "$t $fid")
        }
    }

    /** ELEC-1: Copeland TI D7.8.1 - normal 1.05-4.2 bar (15-61 psi); switch cut-out 0.63 bar (9 psi). */
    @Test fun netOilPressureBands() {
        val t = "refrigeration-walkin-reachin"
        fun s(v: Double) = ck(t, values = mapOf("cp_oil_psig" to 40.0 + v, "cp_crank_psig" to 40.0)).evaluate("cp_net_oil", 1).severity
        assertEquals(Severity.CRITICAL, s(8.9))
        assertEquals(Severity.WATCH, s(9.0))
        assertEquals(Severity.WATCH, s(14.9))
        assertEquals(Severity.OK, s(15.0))
        assertEquals(Severity.OK, s(20.0))
        assertEquals(Severity.OK, s(61.0))
        assertEquals(Severity.WATCH, s(62.0))
    }

    /** ELEC-3: % of FLA / RLA uses the highest leg on three phase; hidden single-phase legs are left out. */
    @Test fun ampsPercentUsesHighestLeg() {
        val three = ck("ahu", values = mapOf("sfm_phase" to "3", "sfm_a_l1" to 9.0, "sfm_a_l2" to 10.6, "sfm_a_l3" to 10.6, "sfm_fla" to 10.0))
        near(106.0, num(three, "sfm_a_pct"), 1e-9, "three phase")
        val single = ck("ahu", values = mapOf("sfm_phase" to "1", "sfm_a_l1" to 9.0, "sfm_a_l2" to 10.6, "sfm_fla" to 10.0))
        near(90.0, num(single, "sfm_a_pct"), 1e-9, "single phase ignores a hidden L2")
        val onlyL1 = ck("ahu", values = mapOf("sfm_phase" to "3", "sfm_a_l1" to 9.0, "sfm_fla" to 10.0))
        near(90.0, num(onlyL1, "sfm_a_pct"), 1e-9, "blank legs skipped")
        assertNull(num(ck("ahu", values = mapOf("sfm_a_l2" to 9.0, "sfm_fla" to 10.0)), "sfm_a_pct"), "L1 required")
    }

    /** XCHECK-1: below 90 F condensing is not blamed on the head control when the unit's own setting is known. */
    @Test fun headPressureJudgedAgainstItsSetting() {
        val t = "refrigeration-walkin-reachin"
        val asset = mapOf<String, Any?>("refrigerant" to "R-404A", "metering_device" to "txv")
        fun rules(v: Map<String, Any?>) = ck(t, asset, v).matchedRules().map { it.rule.id }.toSet()
        // Heatcraft MT single valve about 145 psig: about 67 F condensing at 5,000 ft
        val noSetting = rules(mapOf("cl_psig" to 145.0))
        assertTrue("dx_r_head_low" in noSetting && "dx_r_head_below_setting" !in noSetting, noSetting.toString())
        val atSetting = rules(mapOf("cl_psig" to 145.0, "hpc_setting_psig" to 145.0))
        assertTrue("dx_r_head_low" !in atSetting && "dx_r_head_below_setting" !in atSetting, atSetting.toString())
        val below = rules(mapOf("cl_psig" to 110.0, "hpc_setting_psig" to 145.0))
        assertTrue("dx_r_head_below_setting" in below && "dx_r_head_low" !in below, below.toString())
        val noControl = rules(mapOf("cl_psig" to 145.0, "hpc_type" to "none"))
        assertTrue("dx_r_head_low" !in noControl, noControl.toString())
        near(67.2, num(ck(t, asset, mapOf("cl_psig" to 145.0)), "cl_sat", 1), 0.3, "R-404A bubble at 145 psig, 5,000 ft")
    }

    /** XCHECK-2: Comfort Alert flash codes belong to Copeland scrolls (Z*); CoreSense to Discus 2D-6D; scoped by compressor model. */
    @Test fun comfortAlertAndCoreSenseKeptApart() {
        val ov = TestData.overlay("refrigeration-walkin-reachin--copeland")
        val m = Overlays.merge(TestData.template("refrigeration-walkin-reachin"), listOf(ov)).template
        fun hits(model: String?) = ck(m, if (model == null) emptyMap() else mapOf("condensing_unit.compressor_model" to model), emptyMap(), overlays = listOf(ov))
            .faultLookup("3").associate { it.id to it.scope }
        val discus = hits("3DA3-0300")
        assertEquals(ItemScope.OUT, discus["copeland-cp-007"])
        assertEquals(ItemScope.IN, discus["copeland-cp-019"])
        val scroll = hits("ZS21K4E-TF5")
        assertEquals(ItemScope.IN, scroll["copeland-cp-007"])
        assertEquals(ItemScope.OUT, scroll["copeland-cp-019"])
        val unknown = hits(null)
        assertEquals(ItemScope.MODEL_NOT_ENTERED, unknown["copeland-cp-007"])
        assertEquals(ItemScope.MODEL_NOT_ENTERED, unknown["copeland-cp-019"])
    }

    /** VFD-1: a 208-240 V drive accepts 176.8-264 V (ABB +10/-15% of the rated range). */
    @Test fun driveSupplyWindowFromRatedRange() {
        val cls = mapOf("drive_supply_class" to "208_240")
        assertEquals(Severity.OK, sev("vfd", "pw_v_l1_l2", 240.0, cls))
        assertEquals(Severity.OK, sev("vfd", "pw_v_l1_l2", 200.0, cls))
        assertEquals(Severity.ALERT, sev("vfd", "pw_v_l1_l2", 176.0, cls))
        assertEquals(Severity.ALERT, sev("vfd", "pw_v_l1_l2", 265.0, cls))
        assertEquals(Severity.OK, sev("vfd", "pw_v_l1_l3", 330.0, mapOf("drive_supply_class" to "380_480")))
        assertEquals(Severity.ALERT, sev("vfd", "pw_v_l1_l2", 240.0, mapOf("nameplate_volts" to 208.0)), "one rated voltage: -15/+10 of it")
    }

    /** VFD-2: drive output limit derates 1% per 100 m above 1000 m from the site elevation. */
    @Test fun driveOutputLimitFollowsElevation() {
        near(94.76, num(ck("vfd", elev = 5000.0), "drv_out_limit_pct"), 0.01, "5,000 ft")
        near(82.57, num(ck("vfd", elev = 9000.0), "drv_out_limit_pct"), 0.01, "9,000 ft")
        near(100.0, num(ck("vfd", elev = 0.0), "drv_out_limit_pct"), 1e-9, "sea level")
        val v = mapOf("drv_out_a_l1" to 90.0, "drv_out_a_l2" to 90.0, "drv_out_a_l3" to 90.0, "drv_rated_a" to 100.0)
        assertEquals(Severity.OK, ck("vfd", values = v, elev = 5000.0).evaluate("drv_out_pct_drive").severity)
        assertEquals(Severity.WATCH, ck("vfd", values = v, elev = 9000.0).evaluate("drv_out_pct_drive").severity)
    }

    /** VFD-3: drive input imbalance alerts at the drive maker's 3%, not a rooftop unit's 2%. */
    @Test fun driveImbalanceBands() {
        fun s(l3: Double) = ck("vfd", mapOf("phase" to "3"), mapOf("pw_v_l1_l2" to 480.0, "pw_v_l2_l3" to 480.0, "pw_v_l1_l3" to l3)).let { c ->
            c.evaluate("pw_v_imbalance").severity to c.matchedRules().any { it.rule.id == "pw_r_v_imb" } }
        assertEquals(Severity.WATCH to false, s(462.0))   // about 2.5 %
        assertEquals(Severity.ALERT to true, s(450.0))    // about 4.2 %
        assertEquals(Severity.CRITICAL to true, s(430.0)) // about 7.1 %
    }

    /** DX-1 (Duet): walk-in superheat needs the application and a TXV/EEV; no AC fallback. */
    @Test fun walkInSuperheatTargets() {
        val t = "refrigeration-walkin-reachin"
        fun ev(asset: Map<String, Any?>) = ck(t, mapOf<String, Any?>("refrigerant" to "R-404A") + asset, mapOf("ce_psig" to 20.0, "ce_temp" to 0.0)).evaluate("ce_sh", 1)
        assertEquals("info", ev(emptyMap()).target!!.kind)
        assertNull(ev(emptyMap()).severity)
        assertEquals("info", ev(mapOf("application" to "low_temp", "metering_device" to "captube")).target!!.kind)
        assertEquals("range", ev(mapOf("application" to "low_temp", "metering_device" to "txv")).target!!.kind)
        assertEquals("range", ev(mapOf("application" to "medium_temp")).target!!.kind)
    }

    /** REFCRAC-1: on a Heatcraft unit cooler 6-10 F superheat (10 F TD) is normal. */
    @Test fun heatcraftUnitCoolerSuperheat() {
        val t = "refrigeration-walkin-reachin"
        val ov = TestData.overlay("refrigeration-walkin-reachin--heatcraft-evaporator")
        val m = Overlays.merge(TestData.template(t), listOf(ov)).template
        val asset = mapOf<String, Any?>("refrigerant" to "R-404A", "application" to "medium_temp", "metering_device" to "txv")
        // R-404A at 36 psig, 5,000 ft: dew about 0.9 F (CoolProp), so 9.9 F at the outlet is about 9 F superheat
        val v = mapOf<String, Any?>("ce_psig" to 36.0, "ce_temp" to 9.9)
        val base = ck(t, asset, v).evaluate("ce_sh", 1)
        val hc = ck(m, asset, v, overlays = listOf(ov)).evaluate("ce_sh", 1)
        near(9.0, CheckEngine.numberOf(ck(t, asset, v).get("ce_sh", 1)), 1.0, "superheat")
        assertEquals(Severity.WATCH, base.severity, "Sporlan 6-8 F without a maker value")
        assertEquals(Severity.OK, hc.severity, "Heatcraft 6-10 F")
    }

    /** AIR-1 / M7: a low split is a capacity prompt (watch); at 2,000 ft or more a high split is watch too. */
    @Test fun splitDeviationSeverities() {
        for (t in splitTemplates) {
            fun s(dev: Double, elev: Double) = ck(t, emptyMap(), mapOf("air_split" to 20.0 + dev, "air_target_split" to 20.0), elev).evaluate("air_split_dev").severity
            assertEquals(Severity.WATCH, s(-4.0, 0.0), t)
            assertEquals(Severity.OK, s(-3.0, 0.0), t)
            assertEquals(Severity.OK, s(3.0, 0.0), t)
            assertEquals(Severity.ALERT, s(4.0, 0.0), t)
            assertEquals(Severity.WATCH, s(4.0, 5000.0), t)
            assertEquals(Severity.WATCH, s(-4.0, 5000.0), t)
        }
    }

    /** M23: ASHRAE A1 allowable inlet top derates 1 C per 300 m above 900 m (85.9 F at 5,000 ft). */
    @Test fun itInletAllowableDeratesWithElevation() {
        near(85.86, num(ck("crac-crah", elev = 5000.0), "it_inlet_a1_max"), 0.01, "5,000 ft")
        assertEquals(Severity.WATCH, sev("crac-crah", "it_inlet_db", 85.8, elev = 5000.0))
        assertEquals(Severity.CRITICAL, sev("crac-crah", "it_inlet_db", 86.0, elev = 5000.0))
        assertEquals(Severity.WATCH, sev("crac-crah", "it_inlet_db", 89.6, elev = 0.0))
        assertEquals(Severity.CRITICAL, sev("crac-crah", "it_inlet_db", 89.7, elev = 0.0))
        assertEquals(Severity.OK, sev("crac-crah", "it_inlet_db", 75.0, elev = 5000.0))
    }

    /** M4: a resistive heater's watts go with V squared; a 10 kW, 240 V heater on 208 V draws about 36 A. */
    @Test fun heaterAmpsAtMeasuredVoltage() {
        near(36.1, Computer.expectedAmpsResistive(10.0, 208.0, 1.0, "kW", 240.0), 0.05, "rated 240 V")
        near(48.08, Computer.expectedAmpsResistive(10.0, 208.0, 1.0, "kW"), 0.01, "no rated voltage")
        for (t in listOf("rtu-heat-pump", "split-ac-hp", "wall-mount-ac")) {
            val c = ck(t, mapOf(indoor(t, "phase") to "1"), mapOf("eh_kw" to 10.0, "eh_v" to 208.0, "eh_rated_v" to 240.0))
            near(36.1, num(c, "eh_a_expected"), 0.05, t)
            near(48.08, num(ck(t, mapOf(indoor(t, "phase") to "1"), mapOf("eh_kw" to 10.0, "eh_v" to 208.0)), "eh_a_expected"), 0.01, "$t blank rated V")
        }
    }

    /** DX-2: more than a perfect vacuum is judged against the site atmosphere (-12.23 psig at 5,000 ft). */
    @Test fun vacuumFloorFollowsElevation() {
        fun keys(v: Double, elev: Double) = ck("rtu-gas-electric", mapOf("refrigerant" to "R-410A"), mapOf("cs_psig" to v), elev).suspects().map { it.key.substringBefore(':') }
        assertTrue("below_vacuum" in keys(-13.0, 5000.0))
        assertTrue("below_vacuum" !in keys(-12.3, 5000.0))
        assertTrue("below_vacuum" !in keys(-14.0, 0.0))
        assertTrue("below_vacuum" in keys(-15.2, 0.0))
    }

    /** M2 / ELEC-2: rated volts on the tag fill min/max; phase and Hz digits are ignored. */
    @Test fun nameplateVoltRange() {
        fun r(s: String) = Nameplate.voltRange(s).range?.let { it.min to it.max }
        assertEquals(187.0 to 253.0, r("208/230-1-60"))
        assertEquals(187.0 to 253.0, r("208-230V 1PH 60HZ"))
        assertEquals(414.0 to 506.0, r("460-3-60"))
        assertEquals(104.0 to 127.0, r("115-1-60"))
        assertEquals(518.0 to 633.0, r("575/3/60"))
        assertEquals(342.0 to 528.0, r("380-480"))
        assertTrue("AHRI 110" in Nameplate.voltRange("208/230-1-60").range!!.note)
        assertTrue("AHRI 110" !in Nameplate.voltRange("380-480").range!!.note, "208/230 V notes stay off other dual ratings")
        assertNull(r("230/460-3-60"))
        assertNotNull(Nameplate.voltRange("230/460-3-60").problem)
        assertNull(r("208-230/460"))
        assertNull(r("24"))
    }

    /** Every bundled template, and every overlay merged onto its base, still validates. */
    @Test fun everythingValidates() {
        for (f in TestData.allTemplateFiles()) {
            val t = Template.parse(f.readText())
            if (t.isOverlay) continue
            assertEquals(emptyList(), Validator.integrity(t, TestData.refIds), f.name)
        }
        for (f in TestData.allOverlayFiles()) {
            val ov = Template.parse(f.readText())
            val base = TestData.template(ov.extends!!.substringBefore('@'))
            assertEquals(emptyList(), Validator.integrity(Overlays.merge(base, listOf(ov)).template, TestData.refIds), f.name)
        }
    }
}
