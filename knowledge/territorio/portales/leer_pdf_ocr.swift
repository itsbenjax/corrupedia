import AppKit
import Foundation
import PDFKit
import Vision

let pdfData = FileHandle.standardInput.readDataToEndOfFile()
guard let document = PDFDocument(data: pdfData) else {
    exit(2)
}

for argument in CommandLine.arguments.dropFirst() {
    guard let number = Int(argument), number > 0,
          let page = document.page(at: number - 1) else {
        exit(2)
    }
    let thumbnail = page.thumbnail(of: NSSize(width: 1654, height: 2339), for: .mediaBox)
    var bounds = NSRect(origin: .zero, size: thumbnail.size)
    guard let image = thumbnail.cgImage(forProposedRect: &bounds, context: nil, hints: nil) else {
        exit(2)
    }
    let recognition = VNRecognizeTextRequest()
    recognition.recognitionLevel = .accurate
    recognition.recognitionLanguages = ["es-ES"]
    try VNImageRequestHandler(cgImage: image).perform([recognition])
    for line in recognition.results ?? [] {
        if let match = line.topCandidates(1).first {
            print(match.string)
        }
    }
}
