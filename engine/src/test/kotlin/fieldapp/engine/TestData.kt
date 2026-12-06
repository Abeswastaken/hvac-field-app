package fieldapp.engine

import java.io.File
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

object TestData {
    val dir = File(System.getProperty("fieldapp.dataDir") ?: "../data")
    private val refIndex by lazy {
        FieldAppJson.parseToJsonElement(File(dir, "refrigerants/index.json").readText()).jsonObject["refrigerants"]!!.jsonArray
            .associate { it.jsonObject["id"]!!.jsonPrimitive.content to it.jsonObject["file"]!!.jsonPrimitive.content }
    }
    private val cache = mutableMapOf<String, Refrigerant>()
    val refrigerants = RefrigerantProvider { id ->
        refIndex[id]?.let { f -> cache.getOrPut(id) { Refrigerant.parse(File(dir, "refrigerants/$f").readText()) } }
    }
    val computer = Computer(refrigerants)
    fun template(id: String) = Template.parse(File(dir, "templates/$id.json").readText())
    fun overlay(id: String) = Template.parse(File(dir, "overlays/$id.json").readText())
    fun allOverlayFiles() = File(dir, "overlays").listFiles()!!.filter { it.name.endsWith(".json") && it.name != "index.json" }.sortedBy { it.name }
    val refIds: Set<String> by lazy {
        FieldAppJson.parseToJsonElement(File(dir, "references.json").readText()).jsonObject["references"]!!.jsonArray
            .map { it.jsonObject["id"]!!.jsonPrimitive.content }.toSet()
    }
    fun allTemplateFiles() = File(dir, "templates").listFiles()!!.filter { it.name.endsWith(".json") && it.name != "index.json" }.sortedBy { it.name }
}
