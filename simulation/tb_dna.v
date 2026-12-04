
`timescale 1ns / 1ps

module tb_dna_top;

    reg CLK100MHZ = 0;
    reg [1:0] SW = 0;
    reg BTNC = 0;

    wire UART_RXD_OUT;
    wire [15:0] LED;
    wire [7:0] AN;
    wire [6:0] SEG;
    wire DP;

    always #5 CLK100MHZ = ~CLK100MHZ;

    vlsi_project dut (
        .CLK100MHZ(CLK100MHZ),
        .SW(SW),
        .BTNC(BTNC),
        .UART_RXD_OUT(UART_RXD_OUT),
        .LED(LED),
        .AN(AN),
        .SEG(SEG),
        .DP(DP)
    );

    task show_result;
        input [1:0] sample_id;
        begin
            SW = sample_id;
            #20;

            $display("%0d       %0d       %0d          %0d%%       %b          %b",
                sample_id,
                dut.match_count,
                dut.mismatch_count,
                dut.similarity_percent,
                dut.hbs_variant,
                dut.hbc_variant);
        end
    endtask

    task show_details;
        input [1:0] sample_id;
        begin
            SW = sample_id;
            #20;

            $display("");
            $display("==============================================");
            $display("DETAILED RESULTS - SAMPLE %0d", sample_id);
            $display("==============================================");
            $display("Matching Bases        : %0d / 32",
                dut.match_count);
            $display("Mismatching Bases     : %0d",
                dut.mismatch_count);
            $display("DNA Similarity        : %0d%%",
                dut.similarity_percent);

            if (dut.mutation_present) begin
                $display("Mutation Detected     : YES");
                $display("First Mismatch Base   : %0d",
                    dut.first_mutation_position + 1);
            end
            else begin
                $display("Mutation Detected     : NO");
                $display("First Mismatch Base   : NONE");
            end

            $display("HbS Signature         : %s",
                dut.hbs_variant ? "DETECTED" : "NOT DETECTED");
            $display("HbC Signature         : %s",
                dut.hbc_variant ? "DETECTED" : "NOT DETECTED");

            if (dut.hbs_variant && dut.hbc_variant)
                $display("Target Result         : BOTH SIGNATURES DETECTED");
            else if (dut.hbs_variant)
                $display("Target Result         : HbS SIGNATURE DETECTED");
            else if (dut.hbc_variant)
                $display("Target Result         : HbC SIGNATURE DETECTED");
            else
                $display("Target Result         : NEITHER SIGNATURE DETECTED");
        end
    endtask

    initial begin
        $display("");
        $display("==============================================================");
        $display("       FPGA-BASED HBB DNA SEQUENCE ANALYSIS");
        $display("==============================================================");
        $display("");
        $display("SUMMARY TABLE");
        $display("--------------------------------------------------------------");
        $display("Sample  Matches  Mismatches  Similarity  HbS(1/0)  HbC(1/0)");
        $display("--------------------------------------------------------------");

        show_result(2'b00);
        show_result(2'b01);
        show_result(2'b10);
        show_result(2'b11);

        $display("--------------------------------------------------------------");
        $display("");
        $display("DETAILED SAMPLE RESULTS");

        show_details(2'b00);
        show_details(2'b01);
        show_details(2'b10);
        show_details(2'b11);

        $display("");
        $display("==============================================================");
        $display("SIMULATION COMPLETED");
        $display("==============================================================");

        $finish;
    end

endmodule
