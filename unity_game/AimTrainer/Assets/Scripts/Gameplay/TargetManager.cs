using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using Random = UnityEngine.Random;

public class TargetManager : MonoBehaviour
{
    [SerializeField] private GameObject targetPrefab;
    [SerializeField] private ScoreManager scoreManager;
    [SerializeField] private GameObject leftUp;
    [SerializeField] private GameObject rightDown;
    [SerializeField] private SessionRecorder sessionRecorder;

    private List<GameObject> activeTargets = new List<GameObject>();
    public int targetId = 0;
    public int maxTargets = 30;
    public float maxLifetime = 1.5f;
    public float targetSizeMultiplier = 1.0f;   
    
    // Event notification
    public event Action OnGameFinished;
    public event Action<int> OnTargetSpawned;
    public event Action OnTargetHit;
    public event Action OnTargetTimeout;

    public Vector3 calculateTargetPosition()
    {
        Vector3 leftUpPos = leftUp.transform.position;
        Vector3 rightDownPos = rightDown.transform.position;

        float minX = Mathf.Min(leftUpPos.x, rightDownPos.x);
        float maxX = Mathf.Max(leftUpPos.x, rightDownPos.x);
        float minY = Mathf.Min(leftUpPos.y, rightDownPos.y);
        float maxY = Mathf.Max(leftUpPos.y, rightDownPos.y);
        float minZ = Mathf.Min(leftUpPos.z, rightDownPos.z);
        float maxZ = Mathf.Max(leftUpPos.z, rightDownPos.z);

        float x = Random.Range(minX, maxX);
        float y = Random.Range(minY, maxY);
        float z = Random.Range(minZ, maxZ);

        return new Vector3(x, y, z);
    }

    public void SpawnTarget(Vector3 position)
    {
        GameObject instance = Instantiate(targetPrefab, position, Quaternion.identity);
        instance.transform.localScale *= targetSizeMultiplier;
        activeTargets.Add(instance);

        var targetComponent = instance.GetComponent<Target>();
        if (targetComponent != null)
        {
            targetComponent.OnExpired += HandleTargetExpired;
            targetComponent.OnHit += HandleTargetClicked;

            int newTargetId = targetId;
            Vector3 viewportPosition = Camera.main.WorldToViewportPoint(position);
            targetComponent.InitializeTarget(newTargetId, maxLifetime);
            sessionRecorder.RegisterTarget(newTargetId, viewportPosition);
        }
        else
        {
            Debug.LogWarning("El prefab no tiene el componente Target.");
        }
    }

    public void SpawnNextTarget()
    {
        if (targetId >= maxTargets)
        {
            Debug.Log("Max targets reached. Ending game.");
            OnGameFinished?.Invoke();
            return;
        }

        SpawnTarget(calculateTargetPosition());
        targetId++;

        OnTargetSpawned?.Invoke(targetId); //after incrementing targetId, so it represents till 30/30 (for example)
    }

    private void HandleTargetClicked(Target t)
    {
        sessionRecorder.RegisterHit(t.TargetId);
        OnTargetHit?.Invoke();

        RemoveTarget(t.gameObject);

        SpawnNextTarget();
    }

    private void HandleTargetExpired(Target t)
    {
        sessionRecorder.RegisterTimeout(t.TargetId);
        OnTargetTimeout?.Invoke();

        RemoveTarget(t.gameObject);

        SpawnNextTarget();
    }

    public void RemoveTarget(GameObject target)
    {
        if (target == null) return;

        var targetComp = target.GetComponent<Target>();
        if (targetComp != null)
        {
            // Desuscribimos para evitar fugas de memoria
            targetComp.OnExpired -= HandleTargetExpired;
            targetComp.OnHit -= HandleTargetClicked;
        }

        if (activeTargets.Contains(target))
        {
            activeTargets.Remove(target);
        }

        Destroy(target);
    }

    public void SetMaxTargets(int value)
    {
        maxTargets = value;
    }

    public void ClearTargets()
    {
        for (int i = activeTargets.Count - 1; i >= 0; i--)
        {
            RemoveTarget(activeTargets[i]);
        }

        activeTargets.Clear();
        targetId = 0;
    }

    public void StartGame()
    {
        targetId = 0;
        SpawnNextTarget();
    }
}
