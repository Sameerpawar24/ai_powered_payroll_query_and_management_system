
from src.ai.rag_pipeline import RAGPipeline


def delete_payslips_by_ids(
    payslip_id: int,
) -> bool:
    """
     deletion from Chroma vector DB
    """
    rag = RAGPipeline()

    doc_prefix = f"payslip-{payslip_id}"

    results = rag.vectorstore.get(
        where={"doc_id": doc_prefix},
       
    )

    ids = results.get("ids", [])

    if not ids:
        return False

    rag.vectorstore.delete(ids=ids)
    rag.vectorstore.persist()
    return True


def delete_policy_by_ids(
    policy_id: int,
) -> bool:
    """
     deletion from Chroma vector DB
    """
    rag = RAGPipeline()

   

    results = rag.vectorstore.get(
        where={"doc_id": policy_id},
       
    )

    ids = results.get("ids", [])

    if not ids:
        return False

    rag.vectorstore.delete(ids=ids)
    rag.vectorstore.persist()
    return True




#---------------------------------------------------------------------------------------
# from typing import List, Set
# from src.ai.rag_pipeline import RAGPipeline
# from src.utils.month_utils import MonthEnum
# svc=RAGPipeline()

# from typing import List, Set


# def delete_payslips_by_ids(user_id: int, month: str, year: int) -> bool:
#     rag = RAGPipeline()

#     rag.vectorstore.delete(
#     where={
#         "$and": [
#             {"type": "payslip"},
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year}
#         ]
#     }
# )

#     rag.vectorstore.persist()
#     return True



# # src/service/vectordb_service.py
# from src.ai.rag_pipeline import RAGPipeline

# def delete_payslip_vectors(payslip_id: int) -> bool:
#     rag = RAGPipeline()

#     rag.vectorstore.delete(
#         where={
#             "doc_id": f"payslip-{payslip_id}"
#         }
#     )

#     rag.vectorstore.persist()
#     return True

#------------------------------------------------------------------------------------------

# def delete_payslips_by_ids(
#     user_id: int,
#     month: str,
#     year: int
# ) -> bool:
#     """
#     Deletes all vector chunks for a user's payslip for a given month/year
#     """

#     results = svc.vectorstore.get(
#         where={
#         "$and": [
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year},
#             {"type": "payslips"}
#         ]}
#     )

#     ids = results.get("ids", [])
#     # metadatas = results.get("metadatas", [])

#     if not ids: #or not metadatas:
#         return {"Ids not found"}

#     # Flatten metadata list
#     # flat_metadatas = metadatas[0]

#     # payslip_ids: Set[int] = {
#     #     meta["payslip_id"]
#     #     for meta in flat_metadatas
#     #     if meta and "payslip_id" in meta
#     # }

#     # if not payslip_ids:
#     #     return False
    
#     svc.vectorstore.delete(ids=ids)
# #     where={
# #         "$and": [
# #             {"user_id": user_id},
# #             {"month": month},
# #             {"year": year},
# #             {"type": "payslips"}
# #         ]
# #     }
# # )

#     svc.vectorstore.persist()
#     return True















# def delete_payslips_by_ids(
#     user_id: int,
#     month: str,
#     year: int
# ) -> List[int]:
#     """
#     Returns unique payslip_ids matching user_id + month + year
#     """
#     results = svc.vectorstore.get(
#     where={
#         "$and": [
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year}
#         ]
#     },
#     include=["metadatas"]
# )


#     metadatas = results.get("metadatas", [])
#     payslip_ids: Set[int] = set()

#     for meta in metadatas:
#         if meta and "payslip_id" in meta:
#             payslip_ids.add(meta["payslip_id"])

#     for pid in payslip_ids:
#         svc.vectorstore.delete(
#             where={"payslip_id": pid}
#         )

#     svc.vectorstore.persist()

#     return True



# def delete_payslips_by_ids(self, payslip_ids: List[int]):
   


















# from typing import List, Set
# from src.ai.rag_pipeline import RAGPipeline
# from src.utils.month_utils import MonthEnum
# from typing import List, Set
# from qdrant_client.models import Filter, FieldCondition, MatchValue

# svc=RAGPipeline()


# def delete_payslips_by_ids(user_id: int, month: str, year: int) -> bool:
#     rag = RAGPipeline()

#     # Build a Qdrant filter
#     filt = Filter(
#         must=[
#             FieldCondition(key="type", match=MatchValue(value="payslip")),
#             FieldCondition(key="user_id", match=MatchValue(value=user_id)),
#             FieldCondition(key="month", match=MatchValue(value=month)),
#             FieldCondition(key="year", match=MatchValue(value=year))
#         ]
#     )

#     # Perform deletion
#     rag.vectorstore.delete(
#         collection_name="rag_docs",
#         points_selector=filt
#     )

#     return True


# def delete_payslip_vectors(payslip_id: int) -> bool:
#     rag = RAGPipeline()

#     filt = Filter(
#         must=[
#             FieldCondition(key="doc_id", match=MatchValue(value=f"payslip-{payslip_id}"))
#         ]
#     )
#     rag.vectorstore.delete(
#         collection_name="rag_docs",
#         points_selector=filt
#     )

#     return True






# def delete_payslips_by_ids(user_id: int, month: str, year: int) -> bool:
#     rag = RAGPipeline()

#     rag.vectorstore.delete(
#     where={
#         "$and": [
#             {"type": "payslip"},
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year}
#         ]
#     }
# )

#     rag.vectorstore.persist()
#     return True



# # src/service/vectordb_service.py
# from src.ai.rag_pipeline import RAGPipeline

# def delete_payslip_vectors(payslip_id: int) -> bool:
#     rag = RAGPipeline()

#     rag.vectorstore.delete(
#         where={
#             "doc_id": f"payslip-{payslip_id}"
#         }
#     )

#     rag.vectorstore.persist()
#     return True



# def delete_payslips_by_ids(
#     user_id: int,
#     month: str,
#     year: int
# ) -> bool:
#     """
#     Deletes all vector chunks for a user's payslip for a given month/year
#     """

#     results = svc.vectorstore.get(
#         where={
#         "$and": [
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year},
#             {"type": "payslips"}
#         ]}
#     )

#     ids = results.get("ids", [])
#     # metadatas = results.get("metadatas", [])

#     if not ids: #or not metadatas:
#         return {"Ids not found"}

#     # Flatten metadata list
#     # flat_metadatas = metadatas[0]

#     # payslip_ids: Set[int] = {
#     #     meta["payslip_id"]
#     #     for meta in flat_metadatas
#     #     if meta and "payslip_id" in meta
#     # }

#     # if not payslip_ids:
#     #     return False
    
#     svc.vectorstore.delete(ids=ids)
# #     where={
# #         "$and": [
# #             {"user_id": user_id},
# #             {"month": month},
# #             {"year": year},
# #             {"type": "payslips"}
# #         ]
# #     }
# # )

#     svc.vectorstore.persist()
#     return True















# def delete_payslips_by_ids(
#     user_id: int,
#     month: str,
#     year: int
# ) -> List[int]:
#     """
#     Returns unique payslip_ids matching user_id + month + year
#     """
#     results = svc.vectorstore.get(
#     where={
#         "$and": [
#             {"user_id": user_id},
#             {"month": month},
#             {"year": year}
#         ]
#     },
#     include=["metadatas"]
# )


#     metadatas = results.get("metadatas", [])
#     payslip_ids: Set[int] = set()

#     for meta in metadatas:
#         if meta and "payslip_id" in meta:
#             payslip_ids.add(meta["payslip_id"])

#     for pid in payslip_ids:
#         svc.vectorstore.delete(
#             where={"payslip_id": pid}
#         )

#     svc.vectorstore.persist()

#     return True



# def delete_payslips_by_ids(self, payslip_ids: List[int]):
   
