package com.nxnative;

import android.app.Activity;
import android.content.ContentResolver;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Optional, non-blocking Lumiose Graphics Lab client for Scarlet and Violet sessions. */
final class GraphicsLabBridge {
    private static final String AUTHORITY =
            "com.nxnative.pokemonlegendsza.mali.graphicslab.integration";
    private static final Uri ENDPOINT = Uri.parse("content://" + AUTHORITY);
    private static final long HEARTBEAT_MS = 5000L;
    private static final long RETRY_START_MS = 15000L;
    private static final String TAG = "GraphicsLabBridge";

    interface FrameCounter { long read(); }

    private final Activity activity;
    private final FrameCounter frameCounter;
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final Handler handler = new Handler(Looper.getMainLooper());
    private volatile String sessionId = "";
    private volatile boolean closed;
    private long previousFrames = -1L;
    private long previousTime;
    private int startAttempts;

    private final Runnable heartbeat = new Runnable() {
        @Override public void run() {
            if (closed) return;
            final long frames;
            try { frames = frameCounter.read(); }
            catch (Throwable ignored) {
                handler.postDelayed(this, HEARTBEAT_MS);
                return;
            }
            long now = SystemClock.elapsedRealtime();
            double fps = previousFrames >= 0 && frames >= previousFrames && now > previousTime
                    ? (frames - previousFrames) * 1000.0 / (now - previousTime) : -1.0;
            previousFrames = frames;
            previousTime = now;
            try { worker.execute(() -> sendHeartbeat(frames, fps)); }
            catch (RuntimeException error) { Log.w(TAG, "Unable to queue heartbeat", error); }
            handler.postDelayed(this, HEARTBEAT_MS);
        }
    };

    GraphicsLabBridge(Activity activity, FrameCounter counter) {
        this.activity = activity;
        this.frameCounter = counter;
    }

    void start() { attemptStart(); }

    private void attemptStart() {
        if (closed || !sessionId.isEmpty()) return;
        try {
            worker.execute(() -> {
                if (closed || !sessionId.isEmpty()) return;
                startAttempts++;
                try {
                    Bundle data = new Bundle();
                    String[] game = GameSettings.game(activity);
                    data.putString("title_id", game[0]);
                    data.putString("game_name", game[1]);
                    data.putString("game_version", GameSettings.version(activity));
                    data.putString("port_name", GameSettings.app(activity)[0]);
                    data.putString("port_version", appVersion());
                    data.putString("device_model", android.os.Build.MODEL);
                    data.putString("gpu_name", readGpuName());
                    data.putString("renderer", "Vulkan");
                    Bundle result = call("session_start", data);
                    if (result != null && result.getBoolean("ok", false)) {
                        String startedSession = result.getString("session_id", "");
                        sessionId = startedSession == null ? "" : startedSession;
                        previousFrames = -1L;
                        previousTime = SystemClock.elapsedRealtime();
                        if (!closed && !sessionId.isEmpty()) {
                            Log.i(TAG, "Lab session started: " + sessionId + " / " + game[0]);
                            handler.postDelayed(heartbeat, HEARTBEAT_MS);
                            return;
                        }
                    }
                    String error = result == null ? "NO_PROVIDER_RESPONSE"
                            : result.getString("error", "SESSION_START_REJECTED");
                    Log.w(TAG, "Lab start attempt " + startAttempts + " failed: " + error);
                } catch (Throwable error) {
                    Log.w(TAG, "Lab start attempt " + startAttempts + " failed", error);
                }
                if (!closed) handler.postDelayed(this::attemptStart, RETRY_START_MS);
            });
        } catch (RuntimeException error) {
            if (!closed) Log.w(TAG, "Unable to queue session start", error);
        }
    }

    void close() {
        closed = true;
        handler.removeCallbacks(heartbeat);
        try {
            worker.execute(() -> {
                String id = sessionId;
                if (id.isEmpty()) return;
                Bundle data = new Bundle();
                data.putString("session_id", id);
                data.putString("reason", "activity_destroyed");
                call("session_end", data);
            });
        } catch (RuntimeException ignored) { }
        worker.shutdown();
    }

    private void sendHeartbeat(long frames, double fps) {
        String id = sessionId;
        if (id.isEmpty() || closed) return;
        Bundle data = new Bundle();
        data.putString("session_id", id);
        data.putLong("frame_count", frames);
        data.putDouble("fps", fps);
        appendDeviceTelemetry(data);
        Bundle result = call("session_heartbeat", data);
        if (result == null || !result.getBoolean("ok", false)) {
            String error = result == null ? "NO_PROVIDER_RESPONSE"
                    : result.getString("error", "UNKNOWN_ERROR");
            Log.w(TAG, "Lab heartbeat rejected: " + error);
            if ("UNKNOWN_SESSION".equals(error) && !closed) {
                sessionId = "";
                handler.post(() -> {
                    handler.removeCallbacks(heartbeat);
                    attemptStart();
                });
            }
        }
    }

    /** System RAM, app native heap and Android thermal status; not GPU VRAM. */
    private void appendDeviceTelemetry(Bundle data) {
        try {
            android.app.ActivityManager manager =
                    (android.app.ActivityManager) activity.getSystemService(Activity.ACTIVITY_SERVICE);
            if (manager != null) {
                android.app.ActivityManager.MemoryInfo memory =
                        new android.app.ActivityManager.MemoryInfo();
                manager.getMemoryInfo(memory);
                data.putLong("memory_available_bytes", memory.availMem);
                data.putLong("memory_total_bytes", memory.totalMem);
            }
        } catch (Throwable ignored) { }
        try {
            data.putLong("native_heap_allocated_bytes",
                    android.os.Debug.getNativeHeapAllocatedSize());
        } catch (Throwable ignored) { }
        if (android.os.Build.VERSION.SDK_INT >= 29) {
            try {
                android.os.PowerManager power =
                        activity.getSystemService(android.os.PowerManager.class);
                if (power != null) data.putInt("thermal_status", power.getCurrentThermalStatus());
            } catch (Throwable ignored) { }
        }
    }

    private Bundle call(String method, Bundle data) {
        try {
            ContentResolver resolver = activity.getContentResolver();
            return resolver.call(ENDPOINT, method, null, data);
        } catch (Throwable error) {
            Log.w(TAG, "Lab provider call failed (" + method + ")", error);
            return null;
        }
    }

    private String appVersion() {
        try {
            android.content.pm.PackageInfo info = activity.getPackageManager()
                    .getPackageInfo(activity.getPackageName(), 0);
            return info.versionName == null ? String.valueOf(info.versionCode) : info.versionName;
        } catch (Exception ignored) { return ""; }
    }

    private String readGpuName() {
        File file = new File(GameSettings.dir(activity), "gpu.txt");
        try (BufferedReader reader = new BufferedReader(new FileReader(file))) {
            String line = reader.readLine();
            return line == null ? "" : line.trim();
        } catch (Exception ignored) { return ""; }
    }
}
