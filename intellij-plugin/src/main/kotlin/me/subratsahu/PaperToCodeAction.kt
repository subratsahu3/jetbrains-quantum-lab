package me.subratsahu

import com.intellij.openapi.actionSystem.AnAction
import com.intellij.openapi.actionSystem.AnActionEvent
import com.intellij.openapi.actionSystem.CommonDataKeys
import com.intellij.openapi.ui.Messages

class PaperToCodeAction : AnAction() {
    override fun actionPerformed(event: AnActionEvent) {
        val editor = event.getData(CommonDataKeys.EDITOR) ?: return
        val selected = editor.selectionModel.selectedText?.trim()
        if (selected.isNullOrEmpty()) {
            Messages.showInfoMessage("Highlight an equation or paper snippet first.", "Paper-to-Code")
            return
        }
        val stub = buildString {
            appendLine("\"\"\"Auto-generated benchmark stub from Paper-to-Code.\"\"\"")
            appendLine("# Source snippet: ${selected.replace("\n", " ").take(120)}")
            appendLine("def run_experiment(params: dict) -> dict:")
            appendLine("    raise NotImplementedError('Implement governing equation here')")
        }
        Messages.showInfoMessage(stub, "Generated Python Benchmark Stub")
    }
}
