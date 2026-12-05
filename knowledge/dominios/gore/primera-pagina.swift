import Foundation
import PDFKit
guard CommandLine.arguments.count == 2,
      let pdf = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])),
      let page = pdf.page(at: 0),
      let words = page.string
else { exit(1) }
print(words)
