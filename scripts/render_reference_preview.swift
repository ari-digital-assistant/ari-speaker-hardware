// Native PDFKit rendering of a diagnostic reference export, not image editing.
import Foundation
import AppKit
import PDFKit
let selectedPage = CommandLine.arguments.count == 4 ? (Int(CommandLine.arguments[3]) ?? 0) : 1
guard (3...4).contains(CommandLine.arguments.count), selectedPage > 0,
      let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])),
      let page = doc.page(at: selectedPage - 1) else {
    fputs("Usage: swift scripts/render_reference_preview.swift input.pdf output.png [page-number-from-1]\n", stderr)
    exit(1)
}
let preview = page.thumbnail(of: NSSize(width: 1800, height: 1300), for: .mediaBox)
guard let tiff = preview.tiffRepresentation,
      let bitmap = NSBitmapImageRep(data: tiff),
      let png = bitmap.representation(using: .png, properties: [:]) else { exit(1) }
try png.write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
print("Rendered source PDF page \(selectedPage); total pages: \(doc.pageCount)")
