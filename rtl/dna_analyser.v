
`timescale 1ns / 1ps

module dna_analyser (
    input  wire [1:0] sample_select,

    output reg  [5:0] match_count,
    output reg  [5:0] mismatch_count,
    output reg  [6:0] similarity_percent,
    output reg        mutation_present,
    output reg  [5:0] first_mutation_position,

    output reg        hbs_variant,
    output reg        hbc_variant
);

    // 32-base HBB reference and demonstration samples
    // Encoding: A=00, C=01, G=10, T=11

    localparam [63:0] REFERENCE_DNA = 64'h3AE4DE1D78A20B79;

    localparam [63:0] SAMPLE0 = 64'h3AE4DE1D78A20B79;
    localparam [63:0] SAMPLE1 = 64'h3AE0DE1D78A20B79;
    localparam [63:0] SAMPLE2 = 64'h3AE0D21178220879;
    localparam [63:0] SAMPLE3 = 64'h3AC4DE5D78A20B79;

    reg [63:0] sample_dna;

    integer i;
    integer matches;
    integer mismatches;

    reg first_found;

    always @(*) begin

        // Select sample
        case (sample_select)
            2'b00: sample_dna = SAMPLE0;
            2'b01: sample_dna = SAMPLE1;
            2'b10: sample_dna = SAMPLE2;
            2'b11: sample_dna = SAMPLE3;
            default: sample_dna = SAMPLE0;
        endcase

        // Initialize comparison values
        matches = 0;
        mismatches = 0;
        first_found = 1'b0;
        first_mutation_position = 6'd0;

        // Compare all 32 DNA bases
        for (i = 0; i < 32; i = i + 1) begin

            if (REFERENCE_DNA[63-(2*i) -: 2] ==
                sample_dna[63-(2*i) -: 2]) begin

                matches = matches + 1;

            end
            else begin

                mismatches = mismatches + 1;

                if (!first_found) begin
                    first_mutation_position = i;
                    first_found = 1'b1;
                end

            end
        end

        // Comparison results
        match_count = matches;
        mismatch_count = mismatches;

        similarity_percent = (matches * 100) / 32;

        mutation_present = (mismatches != 0);

        // Detect target variant signatures at fixed positions
        // HbS: coding position 20, A>T
        hbs_variant = (sample_dna[25:24] == 2'b11);

        // HbC: coding position 19, G>A
        hbc_variant = (sample_dna[27:26] == 2'b00);

    end

endmodule
