import Foundation
import PDFKit
import Vision

struct Resultado: Encodable {
    let paginas: Int
    let texto: [String: String]
}

func ordenarFilas(_ resultados: [VNRecognizedTextObservation]) -> [VNRecognizedTextObservation] {
    var filas: [[VNRecognizedTextObservation]] = []
    for observacion in resultados.sorted(by: { $0.boundingBox.midY > $1.boundingBox.midY }) {
        if let primera = filas.last?.first,
           primera.boundingBox.midY - observacion.boundingBox.midY <= 0.005 {
            filas[filas.count - 1].append(observacion)
        } else {
            filas.append([observacion])
        }
    }
    return filas.flatMap { fila in
        fila.sorted { $0.boundingBox.minX < $1.boundingBox.minX }
    }
}

func reconocer(_ pagina: PDFPage, ordenar: Bool) throws -> String {
    let miniatura = pagina.thumbnail(of: CGSize(width: 2400, height: 2400), for: .mediaBox)
    var rect = CGRect(origin: .zero, size: miniatura.size)
    guard let imagen = miniatura.cgImage(forProposedRect: &rect, context: nil, hints: nil) else {
        throw CocoaError(.fileReadCorruptFile)
    }
    let consulta = VNRecognizeTextRequest()
    consulta.recognitionLevel = .accurate
    consulta.recognitionLanguages = ["es-ES", "en-US"]
    consulta.usesLanguageCorrection = false
    try VNImageRequestHandler(cgImage: imagen).perform([consulta])
    let resultados = consulta.results ?? []
    return (ordenar ? ordenarFilas(resultados) : resultados).compactMap {
        $0.topCandidates(1).first?.string
    }.joined(separator: "\n")
}

func ejecutar() throws {
    let datos = FileHandle.standardInput.readDataToEndOfFile()
    guard let documento = PDFDocument(data: datos), !documento.isLocked, documento.pageCount > 0 else {
        throw CocoaError(.fileReadCorruptFile)
    }
    var texto: [String: String] = [:]
    for selector in CommandLine.arguments.dropFirst() {
        let partes = selector.split(separator: ":")
        guard partes.count == 2, let numero = Int(partes[0]), numero > 0,
              let pagina = documento.page(at: numero - 1), ["texto", "ocr", "ocr_filas"].contains(partes[1]) else {
            throw CocoaError(.fileReadCorruptFile)
        }
        texto[selector] = try partes[1] == "texto"
            ? pagina.string ?? "" : reconocer(pagina, ordenar: partes[1] == "ocr_filas")
    }
    let resultado = Resultado(paginas: documento.pageCount, texto: texto)
    FileHandle.standardOutput.write(try JSONEncoder().encode(resultado))
}

do {
    try ejecutar()
} catch {
    FileHandle.standardError.write(Data("No se pudo extraer el PDF o la página.\n".utf8))
    exit(1)
}
