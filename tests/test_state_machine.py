"""
Unit tests for ProcessingStateMachine.

Tests all valid transitions, invalid transitions, concurrent access,
state data persistence, and thread safety.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import pytest
import threading
import time
from core.state_machine import ProcessingStateMachine, ProcessingState


class TestProcessingStateMachine:
    """Test suite for ProcessingStateMachine."""
    
    def test_initial_state(self):
        """Test state machine starts in IDLE state."""
        sm = ProcessingStateMachine()
        assert sm.get_state() == ProcessingState.IDLE
        assert sm.get_transition_count() == 0
    
    def test_valid_transition_idle_to_processing(self):
        """Test valid transition from IDLE to PROCESSING."""
        sm = ProcessingStateMachine()
        success = sm.transition_to(ProcessingState.PROCESSING)
        
        assert success is True
        assert sm.get_state() == ProcessingState.PROCESSING
        assert sm.get_transition_count() == 1
    
    def test_valid_transition_processing_to_paused(self):
        """Test valid transition from PROCESSING to PAUSED."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        success = sm.transition_to(ProcessingState.PAUSED)
        
        assert success is True
        assert sm.get_state() == ProcessingState.PAUSED
        assert sm.get_transition_count() == 2
    
    def test_valid_transition_paused_to_processing(self):
        """Test valid transition from PAUSED back to PROCESSING (resume)."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.PAUSED)
        success = sm.transition_to(ProcessingState.PROCESSING)
        
        assert success is True
        assert sm.get_state() == ProcessingState.PROCESSING
        assert sm.get_transition_count() == 3
    
    def test_valid_transition_processing_to_stopped(self):
        """Test valid transition from PROCESSING to STOPPED."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        success = sm.transition_to(ProcessingState.STOPPED)
        
        assert success is True
        assert sm.get_state() == ProcessingState.STOPPED
    
    def test_valid_transition_processing_to_error(self):
        """Test valid transition from PROCESSING to ERROR."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        success = sm.transition_to(ProcessingState.ERROR, {'error': 'Test error'})
        
        assert success is True
        assert sm.get_state() == ProcessingState.ERROR
        assert sm.get_state_data()['error'] == 'Test error'
    
    def test_valid_transition_stopped_to_idle(self):
        """Test valid transition from STOPPED to IDLE (reset)."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.STOPPED)
        success = sm.transition_to(ProcessingState.IDLE)
        
        assert success is True
        assert sm.get_state() == ProcessingState.IDLE
    
    def test_valid_transition_error_to_idle(self):
        """Test valid transition from ERROR to IDLE (reset)."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.ERROR)
        success = sm.transition_to(ProcessingState.IDLE)
        
        assert success is True
        assert sm.get_state() == ProcessingState.IDLE
    
    def test_invalid_transition_idle_to_paused(self):
        """Test invalid transition from IDLE to PAUSED is rejected."""
        sm = ProcessingStateMachine()
        success = sm.transition_to(ProcessingState.PAUSED)
        
        assert success is False
        assert sm.get_state() == ProcessingState.IDLE  # State unchanged
    
    def test_invalid_transition_idle_to_stopped(self):
        """Test invalid transition from IDLE to STOPPED is rejected."""
        sm = ProcessingStateMachine()
        success = sm.transition_to(ProcessingState.STOPPED)
        
        assert success is False
        assert sm.get_state() == ProcessingState.IDLE
    
    def test_invalid_transition_paused_to_idle(self):
        """Test invalid transition from PAUSED to IDLE is rejected."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.PAUSED)
        success = sm.transition_to(ProcessingState.IDLE)
        
        assert success is False
        assert sm.get_state() == ProcessingState.PAUSED  # State unchanged
    
    def test_state_data_persistence(self):
        """Test state data is persisted across transitions."""
        sm = ProcessingStateMachine()
        
        # Add data during transition
        sm.transition_to(ProcessingState.PROCESSING, {'video_path': '/test/video.mp4'})
        assert sm.get_state_data()['video_path'] == '/test/video.mp4'
        
        # Data persists across transitions
        sm.transition_to(ProcessingState.PAUSED, {'frame_number': 100})
        data = sm.get_state_data()
        assert data['video_path'] == '/test/video.mp4'
        assert data['frame_number'] == 100
    
    def test_state_data_immutability(self):
        """Test returned state data is a copy (immutable)."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING, {'count': 0})
        
        # Get data and modify it
        data = sm.get_state_data()
        data['count'] = 999
        
        # Original data should be unchanged
        assert sm.get_state_data()['count'] == 0
    
    def test_set_state_data(self):
        """Test setting individual state data values."""
        sm = ProcessingStateMachine()
        sm.set_state_data('test_key', 'test_value')
        
        assert sm.get_state_data()['test_key'] == 'test_value'
    
    def test_clear_state_data(self):
        """Test clearing all state data."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING, {'key1': 'value1', 'key2': 'value2'})
        
        sm.clear_state_data()
        assert len(sm.get_state_data()) == 0
    
    def test_transition_history(self):
        """Test transition history is recorded."""
        sm = ProcessingStateMachine()
        
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.PAUSED)
        sm.transition_to(ProcessingState.PROCESSING)
        
        history = sm.get_transition_history()
        assert len(history) == 3
        
        # Most recent first
        assert history[0].to_state == ProcessingState.PROCESSING
        assert history[1].to_state == ProcessingState.PAUSED
        assert history[2].to_state == ProcessingState.PROCESSING
    
    def test_transition_history_limit(self):
        """Test transition history respects limit parameter."""
        sm = ProcessingStateMachine()
        
        # Make 5 transitions
        for _ in range(5):
            sm.transition_to(ProcessingState.PROCESSING)
            sm.transition_to(ProcessingState.PAUSED)
        
        history = sm.get_transition_history(limit=3)
        assert len(history) == 3
    
    def test_is_in_state(self):
        """Test is_in_state helper method."""
        sm = ProcessingStateMachine()
        
        assert sm.is_in_state(ProcessingState.IDLE) is True
        assert sm.is_in_state(ProcessingState.PROCESSING) is False
        
        sm.transition_to(ProcessingState.PROCESSING)
        assert sm.is_in_state(ProcessingState.PROCESSING) is True
        assert sm.is_in_state(ProcessingState.IDLE) is False
    
    def test_can_transition_to(self):
        """Test can_transition_to validation method."""
        sm = ProcessingStateMachine()
        
        # From IDLE
        assert sm.can_transition_to(ProcessingState.PROCESSING) is True
        assert sm.can_transition_to(ProcessingState.PAUSED) is False
        assert sm.can_transition_to(ProcessingState.STOPPED) is False
        
        # From PROCESSING
        sm.transition_to(ProcessingState.PROCESSING)
        assert sm.can_transition_to(ProcessingState.PAUSED) is True
        assert sm.can_transition_to(ProcessingState.STOPPED) is True
        assert sm.can_transition_to(ProcessingState.ERROR) is True
        assert sm.can_transition_to(ProcessingState.IDLE) is False
    
    def test_reset_from_stopped(self):
        """Test reset method from STOPPED state."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING, {'data': 'test'})
        sm.transition_to(ProcessingState.STOPPED)
        
        success = sm.reset()
        
        assert success is True
        assert sm.get_state() == ProcessingState.IDLE
        assert len(sm.get_state_data()) == 0
        assert sm.get_transition_count() == 0
    
    def test_reset_from_error(self):
        """Test reset method from ERROR state."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        sm.transition_to(ProcessingState.ERROR)
        
        success = sm.reset()
        
        assert success is True
        assert sm.get_state() == ProcessingState.IDLE
    
    def test_reset_from_invalid_state(self):
        """Test reset fails from invalid states."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        
        success = sm.reset()
        
        assert success is False
        assert sm.get_state() == ProcessingState.PROCESSING  # Unchanged
    
    def test_concurrent_transitions(self):
        """Test thread-safe concurrent state transitions."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        
        results = []
        
        def attempt_pause():
            success = sm.transition_to(ProcessingState.PAUSED)
            results.append(('pause', success))
        
        def attempt_stop():
            success = sm.transition_to(ProcessingState.STOPPED)
            results.append(('stop', success))
        
        # Start both threads simultaneously
        t1 = threading.Thread(target=attempt_pause)
        t2 = threading.Thread(target=attempt_stop)
        
        t1.start()
        t2.start()
        
        t1.join()
        t2.join()
        
        # Both transitions are valid from PROCESSING, so both can succeed
        # The key is that they execute atomically without race conditions
        assert len(results) == 2
        
        # Final state should be either PAUSED or STOPPED (whichever executed last)
        final_state = sm.get_state()
        assert final_state in {ProcessingState.PAUSED, ProcessingState.STOPPED}
        
        # Verify transition count is correct (1 initial + 2 concurrent = 3)
        assert sm.get_transition_count() == 3
    
    def test_concurrent_state_reads(self):
        """Test thread-safe concurrent state reads."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING, {'counter': 0})
        
        read_results = []
        
        def read_state():
            for _ in range(100):
                state = sm.get_state()
                data = sm.get_state_data()
                read_results.append((state, data))
                time.sleep(0.001)
        
        def update_state():
            for i in range(100):
                sm.set_state_data('counter', i)
                time.sleep(0.001)
        
        # Start concurrent reads and writes
        t1 = threading.Thread(target=read_state)
        t2 = threading.Thread(target=update_state)
        
        t1.start()
        t2.start()
        
        t1.join()
        t2.join()
        
        # All reads should have succeeded without errors
        assert len(read_results) == 100
        
        # All states should be PROCESSING
        for state, data in read_results:
            assert state == ProcessingState.PROCESSING
    
    def test_same_state_transition(self):
        """Test transitioning to same state is allowed (no-op)."""
        sm = ProcessingStateMachine()
        sm.transition_to(ProcessingState.PROCESSING)
        
        initial_count = sm.get_transition_count()
        success = sm.transition_to(ProcessingState.PROCESSING)
        
        assert success is True
        assert sm.get_state() == ProcessingState.PROCESSING
        # Transition count should increase even for same-state transition
        assert sm.get_transition_count() == initial_count + 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
