// Person mask (macOS Vision, hair included) for every PNG in a folder: swift mask_vision.swift <frames> <masks>
import Vision
import AppKit
import CoreImage
let a = CommandLine.arguments
let fm = FileManager.default
let ctx = CIContext()
for f in try! fm.contentsOfDirectory(atPath: a[1]).filter({ $0.hasSuffix(".png") }).sorted() {
    let ci = CIImage(contentsOf: URL(fileURLWithPath: a[1] + "/" + f))!
    let req = VNGeneratePersonSegmentationRequest()
    req.qualityLevel = .accurate
    req.outputPixelFormat = kCVPixelFormatType_OneComponent8
    try! VNImageRequestHandler(ciImage: ci).perform([req])
    var m = CIImage(cvPixelBuffer: req.results!.first!.pixelBuffer)
    m = m.transformed(by: CGAffineTransform(scaleX: ci.extent.width / m.extent.width, y: ci.extent.height / m.extent.height))
    let rep = NSBitmapImageRep(cgImage: ctx.createCGImage(m, from: ci.extent)!)
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2] + "/" + f))
}
print("ok")
