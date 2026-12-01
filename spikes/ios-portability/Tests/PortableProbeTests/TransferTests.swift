import XCTest
import PortableProbe

final class TransferTests: XCTestCase {
    func testSignedTransfers() {
        for amount in [-5.0, -1.25, 0.0, 2.5, 8.0] {
            var a = -1.0, b = -1.0
            XCTAssertEqual(cs_transfer(8, 5, amount, &a, &b), 1)
            XCTAssertEqual(a, 8 - amount)
            XCTAssertEqual(b, 5 + amount)
            XCTAssertEqual(a + b, 13)
        }
    }
    func testInvalidInputsLeaveOutputsUntouched() {
        for (initialA, initialB, amount) in [(8.0, 5.0, 9.0), (8, 5, -6), (-1, 5, 0), (8, -1, 0), (.nan, 5, 0), (8, .infinity, 0), (8, 5, .nan), (Double.greatestFiniteMagnitude, Double.greatestFiniteMagnitude, Double.greatestFiniteMagnitude)] {
            var a = 21.0, b = 42.0
            XCTAssertEqual(cs_transfer(initialA, initialB, amount, &a, &b), 0)
            XCTAssertEqual(a, 21)
            XCTAssertEqual(b, 42)
        }
    }
    func testNullOutputRejected() {
        var b = 42.0
        XCTAssertEqual(cs_transfer(8, 5, 1, nil, &b), 0)
        XCTAssertEqual(b, 42)
    }
    func testAliasedOutputsRejected() {
        var result = 42.0
        withUnsafeMutablePointer(to: &result) { pointer in
            XCTAssertEqual(cs_transfer(8, 5, 1, pointer, pointer), 0)
        }
        XCTAssertEqual(result, 42)
    }
}
