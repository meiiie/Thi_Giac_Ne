/**
 * StatsPanel Component
 * Displays vehicle count statistics
 */
import React from 'react';
import { BarChart3 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '../common/Card';

const VEHICLE_CLASSES = ['Car', 'Motorcycle', 'Bus', 'Truck'];

export function StatsPanel({ counts = {} }) {
    return (
        <Card className="flex-1">
            <CardHeader>
                <CardTitle icon={BarChart3}>Real-time Analytics</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
                {VEHICLE_CLASSES.map(cls => (
                    <StatRow
                        key={cls}
                        label={cls}
                        value={counts[cls.toLowerCase()] || 0}
                    />
                ))}
            </CardContent>
        </Card>
    );
}

function StatRow({ label, value }) {
    return (
        <div className="flex items-center justify-between p-3 rounded-lg bg-slate-800/30 border border-slate-800/50">
            <span className="text-sm text-slate-400">{label}</span>
            <span className="text-lg font-mono font-bold text-white">{value}</span>
        </div>
    );
}
