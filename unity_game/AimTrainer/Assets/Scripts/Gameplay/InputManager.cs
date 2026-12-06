using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

public class InputManager : MonoBehaviour
{
    [SerializeField] private Camera mainCamera;
    [SerializeField] private ScoreManager scoreManager;
    [SerializeField] private GameManager gameManager;
    [SerializeField] private SessionRecorder sessionRecorder;
    [SerializeField] private RectTransform gameplayArea;

    // Event to call when a miss click is registered
    public event Action OnMissedClick;

    private void Awake()
    {
        if (mainCamera == null)
        {
            mainCamera = Camera.main;
        }
        else
        {
            Debug.Log("Main camera is already assigned.");
        }
    }

    private void Update()
    {
        if (gameManager.InGame)
        {
            if (!Input.GetMouseButtonDown(0)) return;

            CheckMouseClick();
        }
    }

    private void CheckMouseClick()
    {
        if (!gameManager.InGame || gameManager.IsPaused)
            return;

        if (EventSystem.current != null && EventSystem.current.IsPointerOverGameObject())
        {
            Debug.LogWarning("Click ignored: Pointer is over a UI element.");
            return;
        }
            

        if (!RectTransformUtility.RectangleContainsScreenPoint(gameplayArea, Input.mousePosition, mainCamera))
        {
            Debug.LogWarning("Click ignored: Pointer is outside the gameplay area.");
            return;
        }
            

        Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);

        if (Physics.Raycast(ray, out RaycastHit hit))
        {
            Target target = hit.collider.GetComponent<Target>();

            Vector2 normalizedPos = new Vector2(
                Input.mousePosition.x / Screen.width,
                Input.mousePosition.y / Screen.height
            );

            if (target != null)
            {
                sessionRecorder.RegisterClick(
                    target.TargetId,
                    normalizedPos,
                    true
                );

                target.Hit();
            }
            else
            {
                sessionRecorder.RegisterClick(
                    null,
                    normalizedPos,
                    false
                );
                OnMissedClick?.Invoke();
            }
        }
        else
        {
            Vector2 normalizedPos = new Vector2(
                Input.mousePosition.x / Screen.width,
                Input.mousePosition.y / Screen.height
            );

            sessionRecorder.RegisterClick(
                null,
                normalizedPos,
                false
            );

            OnMissedClick?.Invoke();
        }
    }
}
