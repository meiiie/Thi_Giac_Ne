"""
Unit tests for EventBus.

Tests pub/sub functionality, multiple subscribers, error handling,
event ordering, and thread safety.

Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
"""

import pytest
import threading
import time
from typing import List

from core.event_bus import EventBus
from core.events import Event, FrameProcessedEvent, CountingEvent


class TestEventBus:
    """Test suite for EventBus."""
    
    def test_initialization(self):
        """Test event bus initializes correctly."""
        bus = EventBus()
        assert bus.get_subscriber_count() == 0
        assert bus.get_queue_size() == 0
        assert not bus._running
    
    def test_start_stop(self):
        """Test starting and stopping event bus."""
        bus = EventBus()
        
        # Start
        bus.start()
        assert bus._running is True
        assert bus._worker_thread is not None
        assert bus._worker_thread.is_alive()
        
        # Stop
        bus.stop()
        assert bus._running is False
    
    def test_subscribe_single_handler(self):
        """Test subscribing a single handler."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        subscriber_id = bus.subscribe('test_event', handler)
        
        assert subscriber_id is not None
        assert bus.get_subscriber_count('test_event') == 1
        assert 'test_event' in bus.get_event_types()
    
    def test_subscribe_multiple_handlers_same_event(self):
        """Test multiple handlers for same event type."""
        bus = EventBus()
        
        def handler1(event):
            pass
        
        def handler2(event):
            pass
        
        bus.subscribe('test_event', handler1)
        bus.subscribe('test_event', handler2)
        
        assert bus.get_subscriber_count('test_event') == 2
    
    def test_subscribe_multiple_event_types(self):
        """Test subscribing to multiple event types."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        bus.subscribe('event1', handler)
        bus.subscribe('event2', handler)
        
        assert bus.get_subscriber_count() == 2
        assert 'event1' in bus.get_event_types()
        assert 'event2' in bus.get_event_types()
    
    def test_unsubscribe(self):
        """Test unsubscribing from event."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        subscriber_id = bus.subscribe('test_event', handler)
        assert bus.get_subscriber_count('test_event') == 1
        
        success = bus.unsubscribe('test_event', subscriber_id)
        assert success is True
        assert bus.get_subscriber_count('test_event') == 0
    
    def test_unsubscribe_nonexistent(self):
        """Test unsubscribing nonexistent subscriber."""
        bus = EventBus()
        
        success = bus.unsubscribe('test_event', 'nonexistent_id')
        assert success is False
    
    def test_unsubscribe_all(self):
        """Test unsubscribing from all events."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        subscriber_id = bus.subscribe('event1', handler, 'test_sub')
        bus.subscribe('event2', handler, 'test_sub')
        bus.subscribe('event3', handler, 'test_sub')
        
        assert bus.get_subscriber_count() == 3
        
        removed = bus.unsubscribe_all('test_sub')
        assert removed == 3
        assert bus.get_subscriber_count() == 0
    
    def test_publish_and_receive(self):
        """Test publishing and receiving events."""
        bus = EventBus()
        bus.start()
        
        try:
            received_events = []
            
            def handler(event):
                received_events.append(event)
            
            bus.subscribe('test_event', handler)
            
            # Publish event
            event = Event(event_type='test_event', data={'test': 'data'})
            success = bus.publish(event)
            
            assert success is True
            
            # Wait for processing
            time.sleep(0.2)
            
            assert len(received_events) == 1
            assert received_events[0].event_type == 'test_event'
            assert received_events[0].data['test'] == 'data'
        finally:
            bus.stop(timeout=1.0)
    
    def test_publish_to_multiple_subscribers(self):
        """Test event delivered to all subscribers."""
        bus = EventBus()
        bus.start()
        
        try:
            received1 = []
            received2 = []
            received3 = []
            
            def handler1(event):
                received1.append(event)
            
            def handler2(event):
                received2.append(event)
            
            def handler3(event):
                received3.append(event)
            
            bus.subscribe('test_event', handler1)
            bus.subscribe('test_event', handler2)
            bus.subscribe('test_event', handler3)
            
            # Publish event
            event = Event(event_type='test_event')
            bus.publish(event)
            
            # Wait for processing
            time.sleep(0.2)
            
            assert len(received1) == 1
            assert len(received2) == 1
            assert len(received3) == 1
        finally:
            bus.stop(timeout=1.0)
    
    def test_error_isolation(self):
        """Test error in one handler doesn't affect others."""
        bus = EventBus()
        
        try:
            bus.start()
            
            received = []
            error_occurred = []
            
            def failing_handler(event):
                error_occurred.append(True)
                raise ValueError("Test error")
            
            def working_handler(event):
                received.append(event)
            
            # Subscribe both handlers
            bus.subscribe('test_event', failing_handler)
            bus.subscribe('test_event', working_handler)
            
            # Publish event
            event = Event(event_type='test_event')
            success = bus.publish(event)
            assert success is True
            
            # Wait for processing
            time.sleep(0.5)
            
            # Working handler should still receive event
            assert len(received) == 1, f"Expected 1 event, got {len(received)}"
            
            # Error should have occurred
            assert len(error_occurred) == 1, "Failing handler should have been called"
            
            # Error count should be incremented
            stats = bus.get_stats()
            assert stats['total_errors'] > 0, f"Expected errors > 0, got {stats['total_errors']}"
        finally:
            # Force stop
            bus._running = False
            time.sleep(0.2)
            if bus._worker_thread and bus._worker_thread.is_alive():
                bus._worker_thread.join(timeout=0.5)
            bus.stop(timeout=0.5)
    
    def test_event_ordering(self):
        """Test events are processed in FIFO order."""
        bus = EventBus()
        bus.start()
        
        try:
            received_order = []
            
            def handler(event):
                received_order.append(event.data['order'])
                time.sleep(0.01)  # Small delay to ensure sequential processing
            
            bus.subscribe('test_event', handler)
            
            # Publish events in order
            for i in range(10):
                event = Event(event_type='test_event', data={'order': i})
                bus.publish(event)
            
            # Wait for all events to process
            time.sleep(0.5)
            
            # Check order
            assert received_order == list(range(10))
        finally:
            bus.stop(timeout=2.0)
    
    def test_publish_without_start(self):
        """Test publishing without starting bus fails gracefully."""
        bus = EventBus()
        
        event = Event(event_type='test_event')
        success = bus.publish(event)
        
        assert success is False
    
    def test_publish_to_nonexistent_event_type(self):
        """Test publishing to event type with no subscribers."""
        bus = EventBus()
        bus.start()
        
        event = Event(event_type='nonexistent_event')
        success = bus.publish(event)
        
        assert success is True  # Should succeed even with no subscribers
        
        time.sleep(0.1)
        
        bus.stop()
    
    def test_queue_full_handling(self):
        """Test behavior when event queue is full."""
        # Create bus with small queue
        bus = EventBus(max_queue_size=5)
        bus.start()
        
        try:
            # Don't subscribe any handlers so events stay in queue
            
            # Fill queue
            for i in range(5):
                event = Event(event_type='test_event', data={'i': i})
                success = bus.publish(event)
                assert success is True
            
            # Try to add one more (should fail)
            event = Event(event_type='test_event', data={'i': 999})
            success = bus.publish(event)
            assert success is False
        finally:
            bus.stop(timeout=1.0)
    
    def test_context_manager(self):
        """Test using event bus as context manager."""
        received = []
        
        def handler(event):
            received.append(event)
        
        with EventBus() as bus:
            bus.subscribe('test_event', handler)
            
            event = Event(event_type='test_event')
            bus.publish(event)
            
            time.sleep(0.2)
        
        # Bus should be stopped after context
        assert len(received) == 1
    
    def test_get_stats(self):
        """Test getting event bus statistics."""
        bus = EventBus()
        bus.start()
        
        try:
            def handler(event):
                pass
            
            bus.subscribe('event1', handler)
            bus.subscribe('event2', handler)
            
            # Publish some events
            for i in range(5):
                bus.publish(Event(event_type='event1'))
            
            time.sleep(0.2)
            
            stats = bus.get_stats()
            
            assert stats['running'] is True
            assert stats['total_events_processed'] >= 5
            assert stats['subscriber_count'] == 2
            assert 'event1' in stats['event_types']
            assert 'event2' in stats['event_types']
        finally:
            bus.stop(timeout=1.0)
    
    def test_concurrent_subscriptions(self):
        """Test thread-safe concurrent subscriptions."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        def subscribe_many():
            for i in range(100):
                bus.subscribe(f'event_{i % 10}', handler)
        
        # Start multiple threads subscribing
        threads = [threading.Thread(target=subscribe_many) for _ in range(5)]
        
        for t in threads:
            t.start()
        
        for t in threads:
            t.join()
        
        # Should have 500 total subscriptions (5 threads * 100 each)
        assert bus.get_subscriber_count() == 500
    
    def test_concurrent_publish(self):
        """Test thread-safe concurrent publishing."""
        bus = EventBus()
        bus.start()
        
        try:
            received = []
            lock = threading.Lock()
            
            def handler(event):
                with lock:
                    received.append(event)
            
            bus.subscribe('test_event', handler)
            
            def publish_many():
                for i in range(50):
                    event = Event(event_type='test_event', data={'i': i})
                    bus.publish(event)
            
            # Start multiple threads publishing
            threads = [threading.Thread(target=publish_many) for _ in range(5)]
            
            for t in threads:
                t.start()
            
            for t in threads:
                t.join()
            
            # Wait for all events to process
            time.sleep(1.0)
            
            # Should have received 250 events (5 threads * 50 each)
            assert len(received) == 250
        finally:
            bus.stop(timeout=2.0)
    
    def test_graceful_shutdown_with_pending_events(self):
        """Test graceful shutdown flushes pending events."""
        bus = EventBus()
        bus.start()
        
        try:
            received = []
            
            def slow_handler(event):
                time.sleep(0.05)  # Slow processing
                received.append(event)
            
            bus.subscribe('test_event', slow_handler)
            
            # Publish many events
            for i in range(10):
                bus.publish(Event(event_type='test_event', data={'i': i}))
            
            # Stop immediately (should wait for events to process)
            bus.stop(timeout=3.0)
            
            # All events should be processed
            assert len(received) == 10
        except:
            bus.stop(timeout=1.0)
            raise
    
    def test_custom_subscriber_id(self):
        """Test using custom subscriber ID."""
        bus = EventBus()
        
        def handler(event):
            pass
        
        subscriber_id = bus.subscribe('test_event', handler, 'my_custom_id')
        
        assert subscriber_id == 'my_custom_id'
        
        success = bus.unsubscribe('test_event', 'my_custom_id')
        assert success is True


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
