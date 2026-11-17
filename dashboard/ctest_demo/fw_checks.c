/* A stand-in for a Unity test program: 24 passing tests, one line each in the form
 * file:line:name:PASS. __FILE__ is the path the compiler was given, so the length of every line
 * depends on where the source tree is checked out. */
#include <stdio.h>

#define PASS(name) printf("%s:%d:" #name ":PASS\n", __FILE__, __LINE__)

int main(void)
{
    PASS(test_new_buffer_is_empty);
    PASS(test_push_reports_no_overwrite_until_full);
    PASS(test_overwrite_drops_the_oldest_sample);
    PASS(test_get_past_the_end_fails);
    PASS(test_mean_of_a_full_buffer);
    PASS(test_median_rejects_a_single_spike);
    PASS(test_stored_samples_match_what_was_pushed);
    PASS(test_crc_matches_the_published_check_value);
    PASS(test_round_trip_of_a_short_payload);
    PASS(test_round_trip_of_an_empty_payload);
    PASS(test_round_trip_of_the_longest_payload);
    PASS(test_encode_refuses_a_payload_that_is_too_long);
    PASS(test_decode_rejects_a_frame_that_is_too_short);
    PASS(test_decode_rejects_a_wrong_sync_byte);
    PASS(test_decode_rejects_a_damaged_payload);
    PASS(test_decode_resynchronises_after_noise);
    PASS(test_sampler_starts_in_the_idle_state);
    PASS(test_sampler_reports_each_period);
    PASS(test_sampler_drops_nothing_at_full_rate);
    PASS(test_sampler_stops_on_request);
    PASS(test_median_of_an_even_window);
    PASS(test_median_of_one_sample);
    PASS(test_stats_mean_of_one_sample);
    PASS(test_stats_mean_of_a_ramp);
    puts("-----------------------");
    puts("24 Tests 0 Failures 0 Ignored");
    puts("OK");
    return 0;
}
