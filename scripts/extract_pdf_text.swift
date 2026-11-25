// Uses macOS PDFKit already present on this machine; installs no dependencies.
// Usage: swift scripts/extract_pdf_text.swift input.pdf [input2.pdf ...]
import Foundation
import PDFKit

for path in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: path)
    guard let document = PDFDocument(url: url) else {
        fputs("Cannot read PDF: \(path)\n", stderr)
        exit(1)
    }
    var output = "Source: \(url.lastPathComponent)\nPages: \(document.pageCount)\n"
    for index in 0..<document.pageCount {
        output += "\n--- PDF page \(index + 1) ---\n"
        output += document.page(at: index)?.string ?? "[No extractable text]"
        output += "\n"
    }
    let destination = url.deletingPathExtension().appendingPathExtension("txt")
    try output.write(to: destination, atomically: true, encoding: .utf8)
    print("\(url.lastPathComponent): \(document.pageCount) pages -> \(destination.lastPathComponent)")
}
