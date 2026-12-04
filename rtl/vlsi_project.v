
`timescale 1ns / 1ps

module vlsi_project (
    input  wire        CLK100MHZ,
    input  wire [1:0]  SW,
    input  wire        BTNC,
    output wire        UART_RXD_OUT,
    output reg  [15:0] LED,
    output reg  [7:0]  AN,
    output reg  [6:0]  SEG,
    output wire        DP
);

    assign DP = 1'b1;

    // DNA analyzer outputs
    wire [5:0] match_count;
    wire [5:0] mismatch_count;
    wire [6:0] similarity_percent;
    wire mutation_present;
    wire [5:0] first_mutation_position;
    wire hbs_variant;
    wire hbc_variant;

    dna_analyser analyser (
        .sample_select(SW),
        .match_count(match_count),
        .mismatch_count(mismatch_count),
        .similarity_percent(similarity_percent),
        .mutation_present(mutation_present),
        .first_mutation_position(first_mutation_position),
        .hbs_variant(hbs_variant),
        .hbc_variant(hbc_variant)
    );

    // LED indicators
    always @(*) begin
        LED = 16'b0;
        LED[0] = mutation_present;
        LED[1] = hbs_variant;
        LED[2] = hbc_variant;
    end

    // Synchronize and detect the center button press
    reg [1:0] btn_sync = 2'b00;
    reg btn_previous = 1'b0;

    wire button_pressed = btn_sync[1] & ~btn_previous;

    always @(posedge CLK100MHZ) begin
        btn_sync <= {btn_sync[0], BTNC};
        btn_previous <= btn_sync[1];
    end

    // UART transmitter
    reg tx_start = 1'b0;
    reg [7:0] tx_data = 8'h00;

    wire tx_busy;
    wire tx_serial;

    assign UART_RXD_OUT = tx_serial;

    uart_tx #(
        .CLKS_PER_BIT(868)
    ) uart_transmitter (
        .clk(CLK100MHZ),
        .tx_start(tx_start),
        .tx_data(tx_data),
        .tx(tx_serial),
        .tx_busy(tx_busy)
    );

    // Snapshot of results for UART transmission
    reg [1:0] saved_sample = 0;
    reg [5:0] saved_matches = 0;
    reg [5:0] saved_mismatches = 0;
    reg [6:0] saved_similarity = 0;
    reg saved_mutation = 0;
    reg [5:0] saved_first_position = 0;
    reg [7:0] saved_variant_status = 0;

    reg [3:0] packet_index = 0;
    reg [1:0] tx_state = 0;

    localparam TX_IDLE      = 2'd0;
    localparam TX_SEND      = 2'd1;
    localparam TX_WAIT_HIGH = 2'd2;
    localparam TX_WAIT_LOW  = 2'd3;

    // Packet:
    // AA, sample ID, matches, mismatches, similarity,
    // mutation flag, first mismatch position, variant flags, 55
    always @(posedge CLK100MHZ) begin
        tx_start <= 1'b0;

        case (tx_state)
            TX_IDLE: begin
                if (button_pressed) begin
                    saved_sample <= SW;
                    saved_matches <= match_count;
                    saved_mismatches <= mismatch_count;
                    saved_similarity <= similarity_percent;
                    saved_mutation <= mutation_present;
                    saved_first_position <= first_mutation_position;

                    // Bit 0 = HbS, bit 1 = HbC
                    saved_variant_status <= {
                        6'b000000, hbc_variant, hbs_variant
                    };

                    packet_index <= 0;
                    tx_state <= TX_SEND;
                end
            end

            TX_SEND: begin
                if (!tx_busy) begin
                    case (packet_index)
                        0: tx_data <= 8'hAA;
                        1: tx_data <= {6'b0, saved_sample};
                        2: tx_data <= {2'b0, saved_matches};
                        3: tx_data <= {2'b0, saved_mismatches};
                        4: tx_data <= {1'b0, saved_similarity};
                        5: tx_data <= {7'b0, saved_mutation};
                        6: tx_data <= {2'b0, saved_first_position};
                        7: tx_data <= saved_variant_status;
                        8: tx_data <= 8'h55;
                        default: tx_data <= 8'h55;
                    endcase

                    tx_start <= 1'b1;
                    tx_state <= TX_WAIT_HIGH;
                end
            end

            TX_WAIT_HIGH: begin
                if (tx_busy)
                    tx_state <= TX_WAIT_LOW;
            end

            TX_WAIT_LOW: begin
                if (!tx_busy) begin
                    if (packet_index == 8) begin
                        tx_state <= TX_IDLE;
                    end
                    else begin
                        packet_index <= packet_index + 1'b1;
                        tx_state <= TX_SEND;
                    end
                end
            end

            default: tx_state <= TX_IDLE;
        endcase
    end

    // Seven-segment display refresh
    // XDC mapping: SEG[0]=A, SEG[1]=B, ..., SEG[6]=G
    // Display similarity as three digits, e.g. 100, 096, 084, 093

    reg [16:0] refresh_counter = 0;
    reg [1:0] digit_select = 0;
    reg [3:0] digit_value;
    reg [6:0] seg_pattern;

    always @(posedge CLK100MHZ) begin
        if (refresh_counter == 17'd99999) begin
            refresh_counter <= 0;

            if (digit_select == 2)
                digit_select <= 0;
            else
                digit_select <= digit_select + 1'b1;
        end
        else begin
            refresh_counter <= refresh_counter + 1'b1;
        end
    end

    always @(*) begin
        case (digit_select)
            2'd0: digit_value = similarity_percent % 10;
            2'd1: digit_value = (similarity_percent / 10) % 10;
            2'd2: digit_value = similarity_percent / 100;
            default: digit_value = 4'd15;
        endcase

        // Active-low patterns ordered as {G,F,E,D,C,B,A}
        case (digit_value)
            0: seg_pattern = 7'b1000000;
            1: seg_pattern = 7'b1111001;
            2: seg_pattern = 7'b0100100;
            3: seg_pattern = 7'b0110000;
            4: seg_pattern = 7'b0011001;
            5: seg_pattern = 7'b0010010;
            6: seg_pattern = 7'b0000010;
            7: seg_pattern = 7'b1111000;
            8: seg_pattern = 7'b0000000;
            9: seg_pattern = 7'b0010000;
            default: seg_pattern = 7'b1111111;
        endcase

        // Map bit 0 to segment A, through bit 6 to segment G
        SEG = {
            seg_pattern[6],
            seg_pattern[5],
            seg_pattern[4],
            seg_pattern[3],
            seg_pattern[2],
            seg_pattern[1],
            seg_pattern[0]
        };

        AN = 8'b11111111;
        AN[digit_select] = 1'b0;
    end

endmodule
