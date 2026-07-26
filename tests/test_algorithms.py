import unittest
import sys
import os

# Ensure the root of the project is on the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cpu_scheduler.models import Process
from cpu_scheduler.algorithms import (
    schedule_fcfs,
    schedule_sjf_non_preemptive,
    schedule_sjf_preemptive,
    schedule_round_robin,
    schedule_priority_non_preemptive,
    schedule_priority_preemptive
)

class TestAlgorithms(unittest.TestCase):
    def setUp(self):
        # A standard academic test dataset
        # P1: AT=0, BT=8, Priority=3
        # P2: AT=1, BT=4, Priority=1
        # P3: AT=2, BT=9, Priority=4
        # P4: AT=3, BT=5, Priority=2
        self.processes = [
            Process("P1", 0, 8, 3),
            Process("P2", 1, 4, 1),
            Process("P3", 2, 9, 4),
            Process("P4", 3, 5, 2),
        ]

    def test_fcfs(self):
        completed, gantt, states = schedule_fcfs(self.processes)
        
        # Verify Gantt chart segments
        expected_gantt = [('P1', 0, 8), ('P2', 8, 12), ('P3', 12, 21), ('P4', 21, 26)]
        self.assertEqual(gantt, expected_gantt)
        
        # Verify specific process metrics
        p1 = next(p for p in completed if p.pid == "P1")
        p2 = next(p for p in completed if p.pid == "P2")
        self.assertEqual(p1.completion_time, 8)
        self.assertEqual(p1.waiting_time, 0)
        self.assertEqual(p2.completion_time, 12)
        self.assertEqual(p2.waiting_time, 7)
        self.assertEqual(p2.response_time, 7)
        
        # Verify state history length (should be total time 26 + 1 final idle state = 27 snapshots)
        self.assertEqual(len(states), 27)

    def test_sjf_non_preemptive(self):
        completed, gantt, states = schedule_sjf_non_preemptive(self.processes)
        
        expected_gantt = [('P1', 0, 8), ('P2', 8, 12), ('P4', 12, 17), ('P3', 17, 26)]
        self.assertEqual(gantt, expected_gantt)
        
        p3 = next(p for p in completed if p.pid == "P3")
        p4 = next(p for p in completed if p.pid == "P4")
        self.assertEqual(p4.completion_time, 17)
        self.assertEqual(p4.waiting_time, 9)
        self.assertEqual(p3.completion_time, 26)
        self.assertEqual(p3.waiting_time, 15)

    def test_sjf_preemptive_srtf(self):
        completed, gantt, states = schedule_sjf_preemptive(self.processes)
        
        expected_gantt = [('P1', 0, 1), ('P2', 1, 5), ('P4', 5, 10), ('P1', 10, 17), ('P3', 17, 26)]
        self.assertEqual(gantt, expected_gantt)
        
        p1 = next(p for p in completed if p.pid == "P1")
        p2 = next(p for p in completed if p.pid == "P2")
        self.assertEqual(p2.completion_time, 5)
        self.assertEqual(p2.waiting_time, 0)
        self.assertEqual(p1.completion_time, 17)
        self.assertEqual(p1.waiting_time, 9)
        self.assertEqual(p1.first_start_time, 0)

    def test_round_robin_q2(self):
        completed, gantt, states = schedule_round_robin(self.processes, time_quantum=2)
        
        # Checking last completion time
        self.assertEqual(gantt[-1][2], 26)
        
        p1 = next(p for p in completed if p.pid == "P1")
        p2 = next(p for p in completed if p.pid == "P2")
        p3 = next(p for p in completed if p.pid == "P3")
        p4 = next(p for p in completed if p.pid == "P4")
        
        self.assertEqual(p2.completion_time, 12)
        self.assertEqual(p2.waiting_time, 7)
        self.assertEqual(p2.response_time, 1)
        self.assertEqual(p1.completion_time, 22)
        self.assertEqual(p4.completion_time, 23)
        self.assertEqual(p3.completion_time, 26)

    def test_priority_non_preemptive(self):
        # Using default: lower priority number = higher priority
        completed, gantt, states = schedule_priority_non_preemptive(self.processes, high_to_low=False)
        expected_gantt = [('P1', 0, 8), ('P2', 8, 12), ('P4', 12, 17), ('P3', 17, 26)]
        self.assertEqual(gantt, expected_gantt)

    def test_priority_preemptive(self):
        completed, gantt, states = schedule_priority_preemptive(self.processes, high_to_low=False)
        expected_gantt = [('P1', 0, 1), ('P2', 1, 5), ('P4', 5, 10), ('P1', 10, 17), ('P3', 17, 26)]
        self.assertEqual(gantt, expected_gantt)

if __name__ == '__main__':
    unittest.main()
