# FPGA-Based DNA Sequence Analyser

**An FPGA-based DNA sequence comparison and mutation-screening prototype using Verilog HDL and Python GUI.**

## 1. Project Overview

This project implements a hardware-based DNA sequence analyser using the **Xilinx Artix-7 FPGA (Nexys A7 development board)**.

The system compares a selected 32-base DNA sample against a predefined reference HBB DNA sequence. It identifies matching and mismatching bases, calculates sequence similarity, checks predefined mutation signatures, and transmits the results to a computer through UART communication.

A Python-based desktop application receives the FPGA output and displays the analysis results through a graphical user interface.

## 2. Objectives

- Implement DNA sequence comparison using Verilog HDL.
- Perform base-wise matching and mismatch detection.
- Calculate DNA sequence similarity.
- Identify the first mismatch position.
- Demonstrate predefined HbS and HbC variant-signature screening.
- Establish UART communication between FPGA and computer.
- Develop a Python GUI to display the results.

## 3. System Architecture

The project consists of three main stages:

**Stage 1 – FPGA Processing**
- Select one of four predefined DNA samples using FPGA switches.
- Compare the selected sequence with the reference sequence.
- Calculate matches, mismatches, and similarity percentage.
- Check predefined variant signatures.

**Stage 2 – UART Communication**
- Package the analysis results into a 9-byte data packet.
- Transmit the packet from the FPGA to the computer.
- Use UART communication at 115200 baud.

**Stage 3 – Python GUI**
- Receive and decode UART data.
- Display DNA analysis results.
- Show sequence similarity and mismatch information.
- Indicate the predefined HbS and HbC signature flags.

## 4. Features

- 32-base DNA sequence comparison.
- Two-bit DNA base encoding.
- Match and mismatch counting.
- Similarity percentage calculation.
- First mismatch position detection.
- Predefined HbS and HbC signature checks.
- UART-based FPGA-to-PC communication.
- Python Tkinter graphical interface.
- Seven-segment display of similarity percentage.
- FPGA LED indicators for mutation and variant flags.

## 5. Technologies Used

| Category | Technology |
|---|---|
| Hardware | Nexys A7 – Artix-7 FPGA |
| HDL | Verilog |
| FPGA Design | Xilinx Vivado |
| Communication | UART |
| Programming | Python 3 |
| GUI | Tkinter |
| Serial Interface | PySerial |
| Simulation | Vivado Simulator |

## 6. Project Directory Structure

```text
FPGA-Based-DNA-Sequence-Analyser/
│
├── README.md
│
├── rtl/
│   ├── vlsi_project.v
│   ├── dna_analyser.v
│   └── uart_tx.v
│
├── simulation/
│   └── tb_dna_top.v
│
└── python_app/
    ├── dna_gui.py
    └── requirements.txt
```

## 7. DNA Sequence Encoding

Each DNA base is represented using two bits:

| DNA Base | Binary Encoding |
|---|---|
| A | 00 |
| C | 01 |
| G | 10 |
| T | 11 |

The reference sequence and selected sample are compared base by base.

The similarity percentage is calculated as:

**Similarity = (Number of Matching Bases / Total Number of Bases) × 100**

For this implementation, the total sequence length is 32 bases.

## 8. UART Data Packet

The FPGA transmits the analysis results using a 9-byte UART packet.

| Byte | Information |
|---|---|
| 0 | Start byte – 0xAA |
| 1 | Sample ID |
| 2 | Number of matches |
| 3 | Number of mismatches |
| 4 | Similarity percentage |
| 5 | Mutation flag |
| 6 | First mismatch position |
| 7 | Variant flags |
| 8 | Stop byte – 0x55 |

The Python application checks the packet structure and displays the received information.

## 9. Running the Python Application

### Prerequisites

Install Python 3 and the required serial communication library.

```bash
pip install -r requirements.txt
```

### Execute the application

Navigate to the Python application folder:

```bash
cd python_app
```

Run:

```bash
python dna_gui.py
```

Connect the FPGA to the computer, select the appropriate COM port, and establish the serial connection.

## 10. FPGA Implementation Workflow

1. Open the project in Xilinx Vivado.
2. Add the Verilog RTL files.
3. Add the Nexys A7 constraint file.
4. Run synthesis and implementation.
5. Generate the bitstream.
6. Program the FPGA board.
7. Connect the FPGA UART output to the computer's serial interface.
8. Run the Python GUI to view the analysis results.

## 11. Learning Outcomes

- RTL design and digital system implementation using Verilog HDL.
- Combinational logic design.
- DNA sequence encoding and comparison.
- UART transmitter design using finite state machines.
- FPGA synthesis and implementation.
- Serial communication between hardware and software.
- Python GUI development and serial data parsing.
- Hardware-software integration.

## 12. Scope and Disclaimer

This project is an educational prototype demonstrating FPGA-based DNA sequence comparison and simplified mutation-signature screening.

The HbS and HbC checks are demonstration checks based on predefined bit positions in the encoded sample. They are not comprehensive genetic variant detection methods.

**This system is not clinically validated and must not be used for medical diagnosis or treatment decisions.**

## 13. Future Improvements

- Support for variable-length DNA sequences.
- Integration of more comprehensive sequence alignment algorithms.
- Support for additional genetic variant signatures.
- Improved UART communication and error handling.
- FPGA resource and timing optimisation.
- Enhanced GUI visualisation.

---

**Project Domain:** VLSI Design | FPGA Development | Digital System Design | Hardware-Software Integration
