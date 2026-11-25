// Native PDFKit rendering of a diagnostic reference export, not image editing.
import Foundation
import AppKit
import PDFKit
guard CommandLine.arguments.count == 3,
      let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])),
      let page = doc.page(at: 0) else {
    fputs("Usage: swift scripts/render_reference_preview.swift input.pdf output.png\n", stderr)
    exit(1)
}
let preview = page.thumbnail(of: NSSize(width: 1800, height: 1300), for: .mediaBox)
guard let tiff = preview.tiffRepresentation,
      let bitmap = NSBitmapImageRep(data: tiff),
      let png = bitmap.representation(using: .png, properties: [:]) else { exit(1) }
try png.write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
print("Rendered reference export first page; total pages: \(doc.pageCount)")
