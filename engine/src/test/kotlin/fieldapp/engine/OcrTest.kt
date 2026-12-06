package fieldapp.engine

import kotlin.test.Test
import kotlin.test.assertEquals

class OcrTest {
    @Test fun matchesCommonTag() {
        val text = """
            MODEL NO. 48TCED08A2A6
            SERIAL NO: 2417C12345
            VOLTS 460 PH 3 HZ 60
            COMPRESSOR RLA 13.7 LRA 83.1
            MIN CIRCUIT AMPACITY 22.3
            MAX FUSE 30
            REFRIGERANT R-410A 9.2 LBS
        """.trimIndent()
        val fields = listOf(
            AssetField("compressor_rla", "Compressor RLA", "number", ocrKeys = listOf("RLA", "R.L.A.")),
            AssetField("mocp", "MOCP", "number", ocrKeys = listOf("MAX FUSE", "MOCP")),
        )
        val m = OcrMatcher.match(text, fields, listOf("R-410A", "R-22")).associateBy { it.key }
        assertEquals("48TCED08A2A6", m["model"]?.value)
        assertEquals("2417C12345", m["serial"]?.value)
        assertEquals("13.7", m["compressor_rla"]?.value)
        assertEquals("30", m["mocp"]?.value)
        assertEquals("R-410A", m["refrigerant"]?.value)
    }
}
