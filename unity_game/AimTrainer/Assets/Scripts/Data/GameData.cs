using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class GameData
{
    public int currentTarget;
    public int totalTargets;

    public int hits;
    public int missedClicks;
    public int timeouts;

    public float elapsedTimeSeconds;

    public float accuracy;
    public float averageReactionMs;
    public float bestReactionMs;

    public void Reset(int maxTargets)
    {
        currentTarget = 0;
        totalTargets = maxTargets;

        hits = 0;
        missedClicks = 0;
        timeouts = 0;

        elapsedTimeSeconds = 0f;

        accuracy = 0f;
        averageReactionMs = 0f;
        bestReactionMs = 0f;
    }
}
