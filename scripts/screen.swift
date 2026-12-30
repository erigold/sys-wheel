import Foundation
import Vision

// Accept a JPEG on stdin. Nothing is persisted by the OCR helper.
let image = FileHandle.standardInput.readDataToEndOfFile()
let handler = VNImageRequestHandler(data: image, options: [:])
for level in [VNRequestTextRecognitionLevel.accurate, .fast] {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = level
    request.usesLanguageCorrection = false
    request.minimumTextHeight = 0.009
    try handler.perform([request])
    for line in request.results ?? [] {
        if let text = line.topCandidates(1).first { print(text.string) }
    }
}
