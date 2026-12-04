"""Disposable Store setup for dispatch tests."""
from pathlib import Path
import tempfile

from automation import control_store as cs
from tests.control_bootstrap_fixtures import H, packet_spec_policy


class DispatchStoreFixture:
    def setUp(self):
        self.prepare_store(self.addCleanup)

    def prepare_store(self, add_cleanup):
        self.root = tempfile.TemporaryDirectory(dir='/dev/shm')
        add_cleanup(self.root.cleanup)
        self.now = 10
        self.packet, self.spec, self.policy = packet_spec_policy()
        self.open_store(add_cleanup)
        self.call('workspace_claim', self.packet, self.packet.candidate, '/scratch/owner')
        self.ticket = self.call('runtime_reserve', self.spec, self.policy)
        self.call('startup_prepare', self.ticket.id)
        self.call('runtime_dispatch', self.ticket.id)

    def open_store(self, add_cleanup):
        self.store = cs.Store(Path(self.root.name) / 'store', cs.Run(100, 5, 8, 2, 2),
            policy=cs.TurnPolicy('synthetic', 'medium', 4096, 16, 2048), queue_bound=8,
            run_id='run', resources=cs.ResourceLimits(3, 1, 2), supervisor_epoch='sup',
            clock=lambda: self.now)
        add_cleanup(self.store.close)

    def call(self, method, *args):
        return self.store.submit(method, *args).result(2)

    def action(self, action):
        return self.call('runtime_action', self.ticket.id, action)

    def created(self):
        request = self.action('create')
        commit = request.commit
        instance = cs.Instance(self.ticket.allocation, self.ticket.name, 'exact-instance', self.ticket.labels)
        receipt = cs.OperationReceipt(cs.record_digest(['create', commit.submission]), self.ticket.id,
            commit.submission, 'create', commit.sequence + 1, 'confirmed', 'materialized', instance, 'fixture', H)
        self.call('allocation_receipt', receipt)
        return request, receipt
